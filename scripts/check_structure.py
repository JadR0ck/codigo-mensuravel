#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_structure.py — mapa rápido de um notebook/script contra o padrão mensurável.

Uso:
    python scripts/check_structure.py caminho/ [--json] [--strict] [--quiet]

Aceita .ipynb, .py e diretórios (busca recursiva por *.ipynb e *.py).

O script vê sinais, não intenção. Use o resultado como ponto de partida de uma
revisão, não como veredito. Saída em português; código de saída 1 com --strict
quando faltar um item crítico (avaliação, baseline ou gabarito).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

SECTIONS = {
    "setup": ["setup", "configurac", "instala", "ambiente", "preparac"],
    "dados": ["dados", "dataset", "corpus", "carga", "documentos", "amostra"],
    "avaliacao": ["harness", "avalia", "metric", "placar", "gabarito", "gold"],
    "baseline": ["baseline", "v0", "modelo base", "linha de base"],
    "iteracoes": ["v1", "versao", "hipotese", "iterac", "abla"],
    "endurecimento": ["schema", "valida", "fallback", "guardrail", "seguranc", "injecc"],
    "custo": ["custo", "token", "preco", "latenc", "vram", "memoria"],
    "fechamento": ["resumo", "fechamento", "conclus", "licoes", "proximo passo"],
}

CRITICAL = {
    "avaliacao": "sem função de avaliação/placar, não há como provar ganho",
    "baseline": "sem baseline (v0/modelo base), não há contra o que comparar",
    "gabarito": "sem gabarito (gold/referência), a avaliação não tem régua",
}

SIGNALS = {
    "versoes_fixas": (r"==\s*\d", "dependências fixadas com =="),
    "segredo_protegido": (r"userdata|getpass|os\.environ|dotenv", "chave fora do código"),
    "funcao_avalia": (r"def\s+(avalia|avaliar|evaluate|score|metric)", "função de avaliação"),
    "gabarito": (r"\bgold\b|gabarito|valor_esperado|referencia|reference", "gabarito/referência"),
    "baseline": (r"\bv0\b|baseline|modelo base|linha de base", "baseline explícita"),
    "custo": (r"\btokens?\b|custo|cost|preco|latenc|vram", "custo/latência medidos"),
    "schema": (r"BaseModel|Literal|jsonschema|schema", "schema de saída"),
    "validacao": (r"def\s+valida|fallback|assert\s|try:\s*\n?\s*except", "validação/fallback/assert"),
    "validacao_fora_do_teste": (r"df_val|holdout|validation_split|validacao_interna|split.*valid", "validação separada do teste"),
    "formato_json": (r"json valido|json_valido|classe_genai|response_format|json_schema", "formato/JSON medido à parte"),
    "repeticao": (r"mcnemar|wilson|rodadas|range\(3\)|repetic", "repetições/IC"),
    "trace": (r"trace|span|callback|langfuse|langsmith|openlit", "trace/observabilidade"),
    "teste_injecao": (r"injec|injection|ataque|ignore as instru", "teste de injeção"),
    "placeholder": (r"SUA VEZ|SUA C[EÉ]LULA|SEU C[OÓ]DIGO|#\s*TODO|TODO:", "células em branco (ok em desafio)"),
}

PENALTY_CRITICAL = 25
KEY_SIGNALS = ["versoes_fixas", "segredo_protegido", "custo", "schema", "validacao"]


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower()


def read_notebook(path: Path) -> tuple[str, str, int]:
    nb = json.loads(path.read_text(encoding="utf-8"))
    md, code = [], []
    n_code = 0
    for cell in nb.get("cells", []):
        src = "".join(cell.get("source", []))
        if cell.get("cell_type") == "markdown":
            md.append(src)
        elif cell.get("cell_type") == "code":
            n_code += 1
            code.append(src)
    return "\n".join(md), "\n".join(code), n_code


def read_python(path: Path) -> tuple[str, str, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
    # comentários e docstrings contam como "markdown" para achar seções
    md = "\n".join(
        line for line in text.splitlines()
        if line.strip().startswith("#") or line.strip().startswith('"""')
    )
    return md, text, text.count("\ndef ") + text.count("\nclass ")


def analyze(path: Path) -> dict:
    if path.suffix == ".ipynb":
        md, code, n_code = read_notebook(path)
    else:
        md, code, n_code = read_python(path)

    full = norm(md + "\n" + code)

    sections = {}
    for name, keys in SECTIONS.items():
        sections[name] = any(k in full for k in keys)

    signals = {}
    for name, (pattern, label) in SIGNALS.items():
        signals[name] = bool(re.search(pattern, full, flags=re.I))

    # "endurecimento" sem schema/validação não conta
    if sections["endurecimento"] and not (signals["schema"] or signals["validacao"]):
        sections["endurecimento"] = False

    present = sum(sections.values())
    key_present = sum(bool(signals.get(k)) for k in KEY_SIGNALS)
    score = round(present / len(SECTIONS) * 70 + key_present / len(KEY_SIGNALS) * 30)

    critical_fail = []
    if not signals["funcao_avalia"]:
        critical_fail.append("avaliacao")
    if not signals["baseline"]:
        critical_fail.append("baseline")
    if not signals["gabarito"]:
        critical_fail.append("gabarito")
    score -= PENALTY_CRITICAL * len(critical_fail)
    score = max(0, score)

    actions = []
    for key in critical_fail:
        actions.append(CRITICAL[key])
    if not signals["versoes_fixas"]:
        actions.append("fixar versões (==) para o resultado ser reproduzível")
    if not signals["custo"]:
        actions.append("medir tokens/latência/custo junto com a qualidade")
    if not signals["validacao"]:
        actions.append("adicionar validação de saída e fallback seguro")
    if not signals["validacao_fora_do_teste"]:
        actions.append("separar validação do teste; escolher a configuração na validação")
    if not signals["formato_json"]:
        actions.append("medir JSON válido separado da acurácia")
    if signals["placeholder"] and path.suffix == ".ipynb":
        actions.append("as células 'SUA VEZ'/TODO são esperadas em desafio; confirme se o enunciado não pede resposta")

    return {
        "arquivo": str(path),
        "tipo": path.suffix.lstrip("."),
        "celulas_codigo": n_code,
        "secoes": sections,
        "sinais": signals,
        "score": score,
        "criticos_faltando": critical_fail,
        "acoes": actions,
    }


def print_report(r: dict, quiet: bool = False) -> None:
    nome = Path(r["arquivo"]).name
    print(f"\n{'=' * 78}\n{nome}  ·  {r['tipo']}  ·  {r['celulas_codigo']} células de código")
    print(f"Score: {r['score']}/100")

    if not quiet:
        ok = [k for k, v in r["secoes"].items() if v]
        missing = [k for k, v in r["secoes"].items() if not v]
        print("  Seções presentes :", ", ".join(ok) or "—")
        if missing:
            print("  Seções ausentes  :", ", ".join(missing))

    if r["criticos_faltando"]:
        print("  ⛔ crítico        :", ", ".join(r["criticos_faltando"]))
    else:
        print("  ✅ críticos        : avaliação, baseline e gabarito presentes")

    if not quiet:
        ativos = [label for name, (_, label) in SIGNALS.items() if r["sinais"].get(name)]
        print("  Sinais           :", "; ".join(ativos) or "—")

    if r["acoes"]:
        print("  Próximas ações:")
        for a in r["acoes"]:
            print("    -", a)


def main() -> int:
    ap = argparse.ArgumentParser(description="Auditoria rápida de estrutura de notebooks/scripts.")
    ap.add_argument("caminho", help="arquivo .ipynb/.py ou diretório")
    ap.add_argument("--json", action="store_true", help="saída JSON")
    ap.add_argument("--strict", action="store_true", help="sai com código 1 se faltar item crítico")
    ap.add_argument("--quiet", action="store_true", help="menos detalhes")
    args = ap.parse_args()

    root = Path(args.caminho)
    if not root.exists():
        print(f"não encontrado: {root}", file=sys.stderr)
        return 2

    if root.is_dir():
        paths = sorted(
            p for p in root.rglob("*")
            if p.suffix in {".ipynb", ".py"} and not p.name.startswith(".")
        )
    else:
        paths = [root]

    if not paths:
        print("nenhum .ipynb/.py encontrado", file=sys.stderr)
        return 2

    results = [analyze(p) for p in paths]

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print_report(r, quiet=args.quiet)
        if len(results) > 1:
            media = round(sum(r["score"] for r in results) / len(results))
            print(f"\n{'=' * 78}\nMédia: {media}/100 em {len(results)} arquivos")

    if args.strict and any(r["criticos_faltando"] for r in results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
