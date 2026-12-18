"""Esqueleto executável de guardrails para agentes.

Princípios demonstrados:
- o modelo propõe; a aplicação valida e executa (o modelo nunca executa);
- flag `allowed` é conferida antes de qualquer efeito colateral;
- erro de dado, negação de permissão, falha transiente e permanente são tratados
  de forma diferente;
- retry só para falha transiente, com teto e contador no estado;
- orçamento de passos/chamadas/tokens e custo fantasma (retrabalho) ficam no estado;
- fallback também passa por validação e permissão;
- tudo vira evento de trace.

Adapte nomes e domínio; mantenha as travas.

Rodar: python3 assets/agent_guardrails.py
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable


# ---------------------------------------------------------------------------
# Classes de erro: a rota depende do tipo, não de uma mensagem qualquer.
# ---------------------------------------------------------------------------
class ToolError(Exception):
    kind = "tool_error"


class ToolDenied(ToolError):
    """Falta a flag allowed / o sistema negou acesso. NÃO tentar de novo."""

    kind = "denied"


class ToolArgumentError(ToolError):
    """Dado/argumento inválido: o agente pode corrigir e pedir de novo."""

    kind = "argument"


class ToolTransient(ToolError):
    """Timeout/429/serviço indisponível: retry limitado pode resolver."""

    kind = "transient"


class ToolPermanent(ToolError):
    """404/contrato quebrado: não adianta repetir."""

    kind = "permanent"


# ---------------------------------------------------------------------------
# Estado e orçamento (não vai para o prompt da LLM).
# ---------------------------------------------------------------------------
@dataclass
class Budget:
    max_steps: int = 6
    max_tool_calls: int = 8
    max_tokens: int = 700
    steps: int = 0
    tool_calls: int = 0
    tokens_used: int = 0
    ghost_tokens: int = 0  # retries, erros de formato, tentativas que falharam

    def can_call_tool(self) -> bool:
        return (
            self.tool_calls < self.max_tool_calls
            and self.tokens_used < self.max_tokens
            and self.steps < self.max_steps
        )

    def charge_tokens(self, tokens: int, *, ghost: bool = False) -> None:
        self.tokens_used += int(tokens)
        if ghost:
            self.ghost_tokens += int(tokens)


@dataclass
class TraceEvent:
    call_id: str
    tool: str
    event: str
    detail: str = ""
    tokens: int = 0


@dataclass
class Tool:
    name: str
    description: str
    effect: str  # "read" | "write" | "money"
    required: tuple[str, ...]
    func: Callable[..., Any]
    allowed: bool = True
    validate_args: Callable[[dict[str, Any]], None] | None = None
    max_attempts: int = 1
    retry_delay_s: float = 0.0
    retryable: bool = False


def _trace(trace: list[TraceEvent], call_id: str | None, tool: str, event: str,
           detail: str = "", tokens: int = 0) -> None:
    trace.append(TraceEvent(call_id or "-", tool, event, detail, tokens))


# ---------------------------------------------------------------------------
# Validação determinística: roda antes de qualquer efeito colateral.
# ---------------------------------------------------------------------------
def validate_call(
    tool: Tool,
    args: dict[str, Any],
    *,
    allowed: bool,
    budget: Budget,
) -> None:
    if not allowed or not tool.allowed:
        raise ToolDenied(f"{tool.name}: ação sem autorização (flag allowed ausente)")
    faltando = [k for k in tool.required if args.get(k) in (None, "")]
    if faltando:
        raise ToolArgumentError(f"{tool.name}: campos obrigatórios ausentes: {faltando}")
    if tool.validate_args is not None:
        tool.validate_args(args)
    if not budget.can_call_tool():
        raise ToolDenied(
            f"{tool.name}: orçamento esgotado "
            f"(steps={budget.steps}/{budget.max_steps}, "
            f"tools={budget.tool_calls}/{budget.max_tool_calls}, "
            f"tokens={budget.tokens_used}/{budget.max_tokens})"
        )


def execute_tool(
    tool: Tool,
    args: dict[str, Any],
    *,
    allowed: bool,
    budget: Budget,
    trace: list[TraceEvent],
    call_id: str | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> Any:
    """Valida, executa e aplica retry apenas para falha transiente."""
    try:
        validate_call(tool, args, allowed=allowed, budget=budget)
    except ToolError as exc:
        _trace(trace, call_id, tool.name, exc.kind, str(exc))
        raise

    attempts = 0
    last_exc: Exception | None = None
    while attempts < max(1, tool.max_attempts):
        attempts += 1
        budget.tool_calls += 1
        try:
            result = tool.func(**args)
            _trace(trace, call_id, tool.name, "ok", f"tentativa {attempts}")
            return result
        except ToolTransient as exc:
            last_exc = exc
            # Retrabalho também é custo: contabilize à parte.
            budget.charge_tokens(20, ghost=True)
            _trace(trace, call_id, tool.name, "transient",
                   f"tentativa {attempts}/{tool.max_attempts}: {exc}", tokens=20)
            if attempts < tool.max_attempts and tool.retryable:
                if tool.retry_delay_s:
                    sleep(tool.retry_delay_s)
                continue
            raise
        except (ToolDenied, ToolArgumentError, ToolPermanent) as exc:
            _trace(trace, call_id, tool.name, exc.kind, str(exc))
            raise
    assert last_exc is not None
    raise last_exc


def execute_with_fallback(
    tool: Tool,
    args: dict[str, Any],
    *,
    allowed: bool,
    budget: Budget,
    trace: list[TraceEvent],
    call_id: str | None = None,
    fallback: Tool | None = None,
    fallback_allowed: bool = False,
    fallback_args: dict[str, Any] | None = None,
) -> Any:
    """Plano B direcionado: negação/transiente -> ferramenta alternativa validada."""
    try:
        return execute_tool(tool, args, allowed=allowed, budget=budget,
                            trace=trace, call_id=call_id)
    except (ToolDenied, ToolTransient) as exc:
        if fallback is None:
            # Parada controlada: o chamador devolve o erro explícito, nunca vazio.
            raise
        _trace(trace, call_id, fallback.name, "fallback",
               f"após {exc.kind}: {exc}")
        return execute_tool(
            fallback,
            fallback_args or {},
            allowed=fallback_allowed,
            budget=budget,
            trace=trace,
            call_id=call_id,
        )


# ---------------------------------------------------------------------------
# Exemplo de uso (domínio de atendimento).
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    trace: list[TraceEvent] = []
    budget = Budget()

    def _valida_pedido(args: dict[str, Any]) -> None:
        if not re.fullmatch(r"ORD-\d{4}", str(args.get("order_id", ""))):
            raise ToolArgumentError("order_id deve seguir o padrão ORD-1234")

    get_order = Tool(
        name="get_order",
        description="Consulta um pedido pelo ID ORD-1234.",
        effect="read",
        required=("order_id",),
        validate_args=_valida_pedido,
        func=lambda order_id: {"order_id": order_id, "status": "em trânsito"},
    )

    chamadas_transientes = {"n": 0}

    def _status_entrega(shipment_id: str) -> dict[str, Any]:
        chamadas_transientes["n"] += 1
        if chamadas_transientes["n"] == 1:
            raise ToolTransient("service_unavailable (timeout simulado)")
        return {"shipment_id": shipment_id, "status": "sem previsão"}

    status_entrega = Tool(
        name="get_delivery_status",
        description="Consulta o status da entrega pelo shipment_id.",
        effect="read",
        required=("shipment_id",),
        func=_status_entrega,
        max_attempts=2,
        retryable=True,
        retry_delay_s=0,
    )

    reembolso = Tool(
        name="refund_order",
        description="Estorna um pedido (ação financeira).",
        effect="money",
        required=("order_id",),
        func=lambda order_id: {"refunded": True, "order_id": order_id},
        allowed=False,  # sem flag não executa
    )

    ticket = Tool(
        name="create_support_ticket",
        description="Abre chamado técnico registrando o motivo.",
        effect="write",
        required=("order_id", "reason"),
        func=lambda order_id, reason: {"ticket": f"TCK-{order_id[-4:]}", "reason": reason},
        allowed=True,
    )

    # 1) leitura normal
    budget.steps += 1
    print("pedido:", execute_tool(get_order, {"order_id": "ORD-2048"},
                                  allowed=True, budget=budget, trace=trace, call_id="1"))

    # 2) dado inválido: nem chama a função (não gasta tool_call)
    budget.steps += 1
    try:
        execute_tool(get_order, {"order_id": "2048"},
                     allowed=True, budget=budget, trace=trace, call_id="2")
    except ToolArgumentError as exc:
        print("argumento:", exc)

    # 3) falha transiente: 1 retry e sucesso; custo fantasma registrado
    budget.steps += 1
    print("entrega:", execute_tool(status_entrega, {"shipment_id": "ENV-9"},
                                    allowed=True, budget=budget, trace=trace, call_id="3"))

    # 4) negação de permissão: sem retry; plano B validado
    budget.steps += 1
    try:
        execute_with_fallback(
            reembolso, {"order_id": "ORD-2048"},
            allowed=False, budget=budget, trace=trace, call_id="4",
            fallback=ticket, fallback_allowed=True,
            fallback_args={"order_id": "ORD-2048",
                           "reason": "usuário sem flag de reembolso"},
        )
    except ToolDenied as exc:
        # Sem fallback disponível, o chamador devolve a recusa explícita.
        print("negado:", exc)
        _trace(trace, "4", "refund_order", "denied", str(exc))

    # 5) limite de chamadas
    budget.max_tool_calls = budget.tool_calls
    try:
        execute_tool(get_order, {"order_id": "ORD-2048"},
                     allowed=True, budget=budget, trace=trace, call_id="5")
    except ToolDenied as exc:
        print("limite:", exc)

    print("\ntrace:")
    for ev in trace:
        print(f"  [{ev.call_id}] {ev.tool}: {ev.event} {ev.detail}")
    print(f"\norçamento: steps={budget.steps}/{budget.max_steps} "
          f"tool_calls={budget.tool_calls}/{budget.max_tool_calls} "
          f"tokens={budget.tokens_used}/{budget.max_tokens} "
          f"ghost_tokens={budget.ghost_tokens}")
