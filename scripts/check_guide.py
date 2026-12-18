#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_guide.py — QA estrutural de um PDF gerado (guia, relatório, apostila).

Uso:
    python scripts/check_guide.py guia.pdf [--json] [--strict]

Verifica:
- tamanho A4, número de páginas, metadados;
- páginas vazias ou quase vazias;
- entradas do sumário fora do intervalo;
- se o título do bookmark aparece na página indicada (pega sumário contaminado);
- proporção de páginas com pouco conteúdo.

Requer PyMuPDF (`pip install pymupdf`). Não julga conteúdo nem estética.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("Instale PyMuPDF para usar este script: pip install pymupdf", file=sys.stderr)
    raise SystemExit(2)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def analyze(path: Path) -> dict:
    doc = fitz.open(path)
    pages = len(doc)
    W, H = doc[0].rect.width, doc[0].rect.height
    empty, low = [], []

    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if len(text) < 80:
            empty.append(i + 1)
        blocks = [b for b in page.get_text("blocks") if b[1] > 50 and b[3] < H - 45]
        if blocks:
            frac = max(b[3] for b in blocks) / H
            if frac < 0.50:
                low.append({"pagina": i + 1, "preenchimento": round(frac, 2)})

    toc = doc.get_toc()
    bad_range, bad_title = [], []
    texts = [norm(p.get_text()) for p in doc]

    for level, title, page in toc:
        if not isinstance(page, int) or page < 1 or page > pages:
            bad_range.append({"titulo": title, "pagina": page})
            continue
        # apêndices: o título do bookmark tem "Apêndice A — ..." e a página só o nome
        needle = title.split("—", 1)[1].strip() if "—" in title else title
        needle = norm(needle)[:45]
        if needle and needle not in texts[page - 1]:
            # tolera página anterior/seguinte por quebra de título
            if page > 1 and needle in texts[page - 2]:
                continue
            if page < pages and needle in texts[page]:
                continue
            bad_title.append({"titulo": title, "pagina": page, "procurado": needle})

    meta = doc.metadata or {}
    a4 = abs(W - 595.28) < 3 and abs(H - 841.89) < 3
    doc.close()

    return {
        "arquivo": str(path),
        "paginas": pages,
        "a4": a4,
        "metadados": {k: bool(meta.get(k)) for k in ("title", "author", "subject", "keywords")},
        "paginas_vazias": empty,
        "paginas_baixas": low,
        "sumario": len(toc),
        "sumario_fora_do_intervalo": bad_range,
        "sumario_titulo_ausente": bad_title,
    }


def print_report(r: dict) -> None:
    print(f"\n{'=' * 78}\n{Path(r['arquivo']).name}")
    print(f"  páginas: {r['paginas']} | A4: {'sim' if r['a4'] else 'NÃO'} | "
          f"sumário: {r['sumario']} entradas")
    print("  metadados:", ", ".join(k for k, v in r["metadados"].items() if v) or "vazios")
    if r["paginas_vazias"]:
        print("  ⛔ páginas quase vazias:", r["paginas_vazias"])
    if r["sumario_fora_do_intervalo"]:
        print("  ⛔ sumário fora do intervalo:", r["sumario_fora_do_intervalo"][:5])
    if r["sumario_titulo_ausente"]:
        print("  ⚠️  título do sumário não encontrado na página:")
        for x in r["sumario_titulo_ausente"][:8]:
            print(f"      p.{x['pagina']}: {x['titulo'][:60]}")
    if r["paginas_baixas"]:
        print("  ⚠️  páginas com pouco conteúdo:", r["paginas_baixas"][:8])
    if not any([r["paginas_vazias"], r["sumario_fora_do_intervalo"],
                r["sumario_titulo_ausente"]]):
        print("  ✅ sem problemas estruturais evidentes")


def main() -> int:
    ap = argparse.ArgumentParser(description="QA estrutural de PDF.")
    ap.add_argument("caminho", help="arquivo .pdf ou diretório")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true",
                    help="sai com código 1 se houver página vazia ou sumário inválido")
    args = ap.parse_args()

    root = Path(args.caminho)
    if not root.exists():
        print(f"não encontrado: {root}", file=sys.stderr)
        return 2

    paths = sorted(root.rglob("*.pdf")) if root.is_dir() else [root]
    if not paths:
        print("nenhum PDF encontrado", file=sys.stderr)
        return 2

    results = [analyze(p) for p in paths]
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print_report(r)

    fail = any(r["paginas_vazias"] or r["sumario_fora_do_intervalo"] for r in results)
    return 1 if args.strict and fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
