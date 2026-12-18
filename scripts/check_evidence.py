#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_evidence.py — encontra afirmações numéricas sem etiqueta de origem.

Uso:
    python scripts/check_evidence.py caminho/ [--json] [--max-untagged 8] [--strict]

Aceita .md, .html/.htm e .txt. Ignora blocos de código (fenced, <pre>, <code>).
Uma etiqueta vale se estiver a até 220 caracteres do número:
    [medido] [relatado] [critério] [bancada] [estimado] [não medido]

O script é heurístico: ele não entende a frase, só procura número + etiqueta.
Use como ponto de partida; a decisão final é humana.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

TAGS = [
    "[medido]", "[relatado]", "[critério]", "[criterio]", "[bancada]",
    "[estimado]", "[não medido]", "[nao medido]",
    # uma tabela pode declarar a origem no caption, sem colchetes
    "medido", "relatado", "bancada", "estimado",
]

NUM = re.compile(
    r"(?:"
    r"\d+(?:[.,]\d+)?\s?%"                    # percentual
    r"|(?:US\$|R\$)\s?\d+(?:[.,]\d+)?"        # dinheiro
    r"|\b\d+\s?/\s?\d+\b"                     # razão 7/20
    r"|\b\d+(?:[.,]\d+)?\s?(?:GiB|GB|MB|ms|s|tokens?|pontos?|dpi|bits?)\b"
    r")",
    flags=re.I,
)


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"<pre\b.*?</pre>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<script\b.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style\b.*?</style>", " ", text, flags=re.S | re.I)
    return text


def to_text(raw: str, suffix: str) -> str:
    raw = strip_code(raw)
    if suffix in {".html", ".htm"}:
        raw = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
        raw = re.sub(r"</p>|</h[1-6]>|</li>|</tr>", "\n", raw, flags=re.I)
        raw = re.sub(r"<[^>]+>", " ", raw)
        raw = html.unescape(raw)
    return raw


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def analyze(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    text = to_text(raw, path.suffix.lower())
    claims = []
    for m in NUM.finditer(text):
        start, end = m.start(), m.end()
        context = norm(text[max(0, start - 600):min(len(text), end + 600)])
        tagged = any(t in context for t in TAGS)
        line = text.count("\n", 0, start) + 1
        excerpt = re.sub(r"\s+", " ", text[max(0, start - 55):end + 55]).strip()
        claims.append({
            "valor": m.group(0),
            "linha": line,
            "etiquetada": tagged,
            "trecho": excerpt,
        })

    total = len(claims)
    tagged = sum(c["etiquetada"] for c in claims)
    untagged = [c for c in claims if not c["etiquetada"]]

    return {
        "arquivo": str(path),
        "afirmacoes_numericas": total,
        "etiquetadas": tagged,
        "sem_etiqueta": len(untagged),
        "exemplos": untagged[:20],
    }


def print_report(r: dict) -> None:
    print(f"\n{'=' * 78}\n{Path(r['arquivo']).name}")
    print(f"  afirmações numéricas: {r['afirmacoes_numericas']} | "
          f"etiquetadas: {r['etiquetadas']} | sem etiqueta: {r['sem_etiqueta']}")
    if r["exemplos"]:
        print("  primeiras sem etiqueta:")
        for c in r["exemplos"]:
            print(f"    L{c['linha']:>4}  {c['valor']:<12}  {c['trecho'][:100]}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Auditoria de etiquetas de evidência.")
    ap.add_argument("caminho", help="arquivo .md/.html/.txt ou diretório")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-untagged", type=int, default=8,
                    help="máximo de números sem etiqueta por arquivo (default: 8)")
    ap.add_argument("--strict", action="store_true",
                    help="sai com código 1 se algum arquivo passar do limite")
    args = ap.parse_args()

    root = Path(args.caminho)
    if not root.exists():
        print(f"não encontrado: {root}", file=sys.stderr)
        return 2

    if root.is_dir():
        paths = sorted(p for p in root.rglob("*")
                       if p.suffix.lower() in {".md", ".html", ".htm", ".txt"}
                       and not p.name.startswith("."))
    else:
        paths = [root]

    if not paths:
        print("nenhum .md/.html/.txt encontrado", file=sys.stderr)
        return 2

    results = [analyze(p) for p in paths]

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print_report(r)
        total = sum(r["afirmacoes_numericas"] for r in results)
        sem = sum(r["sem_etiqueta"] for r in results)
        print(f"\n{'=' * 78}\nTotal: {total} afirmações | {sem} sem etiqueta")

    if args.strict and any(r["sem_etiqueta"] > args.max_untagged for r in results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
