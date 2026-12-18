#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Template de código mensurável.

Copie este arquivo (ou o template.ipynb) e preencha os TODOs na ordem.
A regra: nenhuma versão nova sem uma linha no PLACAR; nenhuma decisão não óbvia
sem uma ficha no DECISIONS.md.

Execute com: python template.py
"""

from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from getpass import getpass
from typing import Callable

from sklearn.metrics import accuracy_score, f1_score

# =============================================================================
# 0. SETUP — reproduzível, chave fora do código
# =============================================================================

MODELO = "seu-modelo-2026-01-01"   # fixe o snapshot, não o alias
SEED = 42

# Nunca deixe a chave em texto plano. No Colab, use o 🔑 Secrets.
try:
    from google.colab import userdata  # type: ignore

    os.environ.setdefault("OPENAI_API_KEY", userdata.get("OPENAI_API_KEY") or "")
except Exception:
    if not os.environ.get("OPENAI_API_KEY") and sys.stdin.isatty():
        os.environ["OPENAI_API_KEY"] = getpass("Cole a sua OPENAI_API_KEY: ")


# =============================================================================
# 1. DADOS — o que entra, qual é o gabarito, onde está a fronteira
# =============================================================================

CATEGORIAS = ["classe_a", "classe_b", "classe_c", "needs_review"]

# Substitua por carga real (JSON, CSV, PDF, banco). Mantenha "id", "texto", "gold".
DADOS: list[dict] = [
    # {"id": "C01", "texto": "...", "gold": "classe_a", "fronteira": False},
]

# Exemplos para o prompt (NUNCA do conjunto acima).
EXEMPLOS: list[dict] = [
    # {"texto": "...", "gold": "classe_a"},
]

# Separe uma validação para escolher a configuração (o teste roda uma vez):
# from sklearn.model_selection import train_test_split
# df_train, df_val = train_test_split(DADOS, test_size=0.2, random_state=SEED)


# =============================================================================
# 2. HARNESS — a mesma régua para todas as versões
# =============================================================================

def normaliza(texto: str) -> str:
    """Limpa a saída antes de comparar. Não esconda erro de formato aqui."""
    return texto.strip().strip("`").rstrip(".").lower()


def wilson(acertos: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """IC95 para proporção; obrigatório quando n é pequeno."""
    if n == 0:
        return (0.0, 0.0)
    p = acertos / n
    den = 1 + z**2 / n
    centro = (p + z**2 / (2 * n)) / den
    meia = z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))


@dataclass
class Placar:
    linhas: list[dict] = field(default_factory=list)

    def adiciona(self, versao: str, validas: int, acertos: int, total: int,
                 acuracia: float, ic95: str, f1_macro: float,
                 fronteira_ok: int, fronteira_total: int,
                 tokens_entrada: float | None = None,
                 tokens_saida: float | None = None) -> dict:
        linha = {
            "versão": versao,
            "válidas": f"{validas}/{total}",
            "acertos": f"{acertos}/{total}",
            "acurácia": round(acuracia, 4),
            "IC95": ic95,
            "F1 macro": round(f1_macro, 4),
            "fronteira": f"{fronteira_ok}/{fronteira_total}",
            "tokens_entrada": tokens_entrada,
            "tokens_saida": tokens_saida,
        }
        self.linhas.append(linha)
        print(linha)
        return linha


PLACAR = Placar()


def avalia(versao: str, saidas: list[str],
           extrai: Callable[[str], str] = normaliza) -> list[dict]:
    """Compara com o gabarito, imprime os erros e registra o placar."""
    previstos = [extrai(s) for s in saidas]
    gold = [d["gold"] for d in DADOS]
    erros = []
    for dado, previsto in zip(DADOS, previstos):
        if previsto != dado["gold"]:
            erros.append({"id": dado["id"], "gold": dado["gold"], "previsto": previsto})

    acertos = sum(p == g for p, g in zip(previstos, gold))
    lo, hi = wilson(acertos, len(gold))
    fronteira = [d for d in DADOS if d.get("fronteira")]
    fronteira_ok = sum(
        p == d["gold"] for d, p in zip(DADOS, previstos) if d.get("fronteira")
    )
    PLACAR.adiciona(
        versao=versao,
        validas=sum(p in CATEGORIAS for p in previstos),
        acertos=acertos,
        total=len(gold),
        acuracia=accuracy_score(gold, previstos),
        ic95=f"{lo:.3f}–{hi:.3f}",
        f1_macro=f1_score(gold, previstos, average="macro",
                          labels=CATEGORIAS, zero_division=0),
        fronteira_ok=fronteira_ok,
        fronteira_total=len(fronteira),
    )
    for erro in erros:
        print("  erro:", erro)
    return erros


# =============================================================================
# 3. BASELINE (v0) — a solução mais simples que funciona
# =============================================================================

def roda(prompt: str) -> str:
    """Conecte o modelo aqui. Devolva o texto bruto, sem normalizar."""
    raise NotImplementedError("Conecte seu modelo (API, modelo local ou regra).")


def classifica_v0(texto: str) -> str:
    """Baseline burra: regra de palavra-chave. Deve ser medida, não descartada."""
    # TODO: implemente a baseline mais simples possível.
    return "needs_review"


# =============================================================================
# 4. VERSÕES (v1..vn) — uma mudança por vez
# =============================================================================

def classifica_v1(texto: str) -> str:
    """Hipótese: ______. Muda apenas ______ em relação à v0."""
    # TODO: implemente a mudança única.
    return classifica_v0(texto)


# =============================================================================
# 4b. VARIANTE — schema fechado (Structured Outputs)
# =============================================================================

# Ver references/playbooks/classificacao-generativa.md para o classificador completo
# (retry, timeout, custo, repetições, validação independente).
SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "classificacao",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                # análise primeiro: tende a fazer o modelo decidir depois de ler
                "analise": {"type": "string",
                            "description": "1–2 frases com o motivo da classe."},
                "classe": {"type": "string", "enum": CATEGORIAS},
            },
            "required": ["analise", "classe"],
            "additionalProperties": False,
        },
    },
}


def classifica_llm(texto: str, cfg: dict) -> "Registro":
    """Conecte o cliente e use response_format=SCHEMA; valide a saída localmente."""
    raise NotImplementedError("Veja o playbook de classificação generativa.")


# =============================================================================
# 5. ENDURECIMENTO — schema, validação, fallback
# =============================================================================

@dataclass
class Registro:
    categoria: str
    justificativa: str
    requer_revisao: bool


FALLBACK = Registro(
    categoria="needs_review",
    justificativa="Falha na classificação automática; encaminhado para revisão.",
    requer_revisao=True,
)


def valida(registro: Registro | Exception) -> list[str]:
    """Regras que o schema não expressa."""
    if isinstance(registro, Exception):
        return ["falha na chamada ou na leitura da resposta"]
    problemas = []
    if registro.categoria not in CATEGORIAS:
        problemas.append(f"categoria fora da lista: {registro.categoria}")
    if len(registro.justificativa) > 200:
        problemas.append("justificativa longa demais")
    return problemas


# =============================================================================
# 6. CUSTO — qualidade e preço na mesma tabela
# =============================================================================

PRECO_ENTRADA = 0.40 / 1_000_000   # US$ por token (ajuste ao provedor)
PRECO_SAIDA = 1.60 / 1_000_000
VOLUME_MENSAL = 5_000 * 30


def custo_mensal(tokens_entrada: float, tokens_saida: float) -> float:
    return round(
        (tokens_entrada * PRECO_ENTRADA + tokens_saida * PRECO_SAIDA) * VOLUME_MENSAL,
        2,
    )


# =============================================================================
# 7. FECHAMENTO — rode, leia, registre
# =============================================================================

def main() -> None:
    if not DADOS:
        print("Preencha DADOS antes de rodar.")
        return

    saidas_v0 = [classifica_v0(d["texto"]) for d in DADOS]
    avalia("v0 · baseline", saidas_v0)

    saidas_v1 = [classifica_v1(d["texto"]) for d in DADOS]
    avalia("v1 · hipótese", saidas_v1)

    print("\nPlacar:")
    for linha in PLACAR.linhas:
        print(" ", linha)

    print("\nO que ainda não foi medido:")
    print("  - tokens reais e latência (conecte o modelo)")
    print("  - teste de injeção e fallback em produção")


if __name__ == "__main__":
    main()
