# Evidence ledger

Copie este arquivo para `results/evidence-ledger.md` no projeto. Uma linha por afirmação
que vai para o guia, relatório ou decision log.

## Regras

- **Uma linha por afirmação numérica ou categórica.** “Acertou 20/20” é uma linha; “ficou
  melhor” precisa de uma linha com a métrica.
- **Etiqueta obrigatória:** `[medido]`, `[relatado]`, `[critério]`, `[bancada]`,
  `[estimado]`, `[não medido]`.
- **Fonte obrigatória:** caminho do log/JSON/CSV/PNG, célula ou trecho do material.
- **Status:** `ok`, `falha`, `parcial`, `nao_executado`.
- Se o status for `falha`/`nao_executado`, diga o motivo exato (chave 401, sem CUDA,
  timeout, custo).
- Não edite uma linha antiga: acrescente uma nova com a data; o histórico é parte da
  evidência.

## Template

| id | afirmação | valor | etiqueta | fonte | comando/célula | ambiente | data | status | notas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | | | | | | | | | |
| E02 | | | | | | | | | |

## Exemplo preenchido

| id | afirmação | valor | etiqueta | fonte | comando/célula | ambiente | data | status | notas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | few-shot sobe a fronteira | 14/14 | [medido] | `results/v2.json` | `demo.ipynb#12` | gpt-4.1-mini, temp 0,5 | 2026-12-05 | ok | 20 avisos, 14 de fronteira |
| E02 | v0 não produz categoria válida | 0/20 | [medido] | `results/v0.json` | `demo.ipynb#8` | idem | 2026-12-05 | ok | saída em parágrafo |
| E03 | int8 ocupa 55% da memória | 4,11/7,49 GiB | [bancada] | `results/bench.json` | `avaliar.py` | A100, transformers 5.20 | 2026-12-05 | ok | reavaliado com a função do notebook |
| E04 | a solução reduz 40% do custo | — | [não medido] | — | — | — | 2026-12-05 | nao_executado | falta baseline de custo |
| E05 | imagens a 30 dpi perdem campos | ≤70/80 | [critério] | `demo.ipynb#27` | assert | Claude Sonnet 5 | 2026-12-05 | ok | critério, não resultado |

## Resumo para o guia

Depois de preencher, gere um resumo:

```markdown
| Notebook | Rodou? | Artefato | Etiqueta | Observação |
| --- | --- | --- | --- | --- |
| 1.1 representação | parcial | results/bert.json | [medido] | API não rodou (401) |
| 3.1 fine-tuning | não | — | [não medido] | sem CUDA/bitsandbytes |
| 5.1 quantização | não | results/bench.json | [bancada] | bancada reavaliada |
```

Esse resumo é o que entra na seção “o que foi medido” do guia. Ele evita a frase vaga
“os resultados foram obtidos” e mostra exatamente o que sustenta cada número.
