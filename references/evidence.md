# Evidência e reprodutibilidade

Uma skill que ensina a medir precisa saber **o que pode afirmar**. Este arquivo define a
hierarquia da evidência, as etiquetas, o plano de teste e o registro que separa “eu rodei”
de “o material diz”.

## Hierarquia da fonte

Quando duas fontes discordam, vale a mais alta:

1. **Artefato da execução atual** — log, JSON, CSV, imagem ou tabela salvos por você, com
   comando, ambiente e data.
2. **Artefato de uma execução anterior** — resposta guardada, bancada, `results.json`,
   notebook com output. Vale se o ambiente e a versão estão registrados.
3. **Texto analítico do material** — o que o notebook afirma a partir da execução de
   preparação.
4. **Critério de aceite** — `assert`, limiar, regra de negócio. Diz o que precisa
   acontecer, não o que aconteceu.
5. **Declaração do usuário** — “no meu teste deu 92%”. Útil como pista, não como medição.
6. **Nenhuma fonte** — `[não medido]`. Não preencha com estimativa disfarçada.

## As etiquetas

Use sempre uma, colada ao número ou à afirmação:

| Etiqueta | Significado | Exige |
| --- | --- | --- |
| `[medido]` | rodado nesta sessão/ambiente | caminho do log/artefato, comando, data |
| `[relatado]` | afirmado pelo material original | arquivo e trecho/capítulo |
| `[critério]` | `assert` ou limiar de aceite | arquivo:linha ou célula |
| `[bancada]` | artefato de execução anterior, reavaliado | caminho do artefato + função de avaliação |
| `[estimado]` | cálculo derivado, com hipóteses | fórmula e hipóteses explícitas |
| `[não medido]` | não há evidência | o que mediria e com qual dado |

Regras:

- Um `[medido]` sem artefato é mentira operacional. Se o log sumiu, rebaixe para
  `[relatado]` ou `[não medido]`.
- Um `[critério]` nunca vira resultado. `assert perdas[-1] < perdas[0]` não é “a perda
  caiu”; é “a execução falha se não cair”.
- Um `[estimado]` precisa das hipóteses junto: “US$ 28,55/mês a 1.000 perguntas/dia,
  US$ 0,40/M e US$ 1,60/M”.
- Uma tabela inteira pode compartilhar a etiqueta no caption, desde que a origem seja
  única. Se misturar linhas medidas e relatadas, etiquete por linha ou separe.

## Matriz de testabilidade

Antes de prometer execução, classifique cada notebook/célula:

| Campo | Valores | Para quê |
| --- | --- | --- |
| runtime | CPU, MPS, CUDA, TPU, API | decide onde roda |
| dependência | biblioteca/versão, modelo, dataset | decide se instala |
| segredo | nenhum, API key, gateway, Langfuse | decide se pede ao usuário |
| tempo | minutos/horas | decide se cabe na sessão |
| custo | grátis, US$/1000 chamadas | decide se pede autorização |
| estado | roda, roda parcial, não roda | entra no plano |
| evidência possível | output, métrica, figura | entra no guia |

Exemplo de triagem (de uma aula real):

| Notebook | Runtime | Segredo | Estado local | Decisão |
| --- | --- | --- | --- | --- |
| representação de texto | CPU/MPS | API só no fim | parcial | rodar seções 1–4; API se a chave validar |
| crew com tracing | API | gateway + Langfuse | não roda | pedir chaves ou usar trace de exemplo |
| fine-tuning QLoRA | CUDA | nenhum | não roda | delegar para GPU/Colab |
| leitura de imagem | API | Anthropic | depende da chave | validar com 1 chamada antes do lote |
| difusão | MPS/CUDA | nenhum | pesado | rodar 1 condição ou delegar |
| quantização/poda | CUDA | nenhum | não roda | usar bancada existente, marcar `[bancada]` |
| métricas de resposta | CPU + API | Anthropic no juiz | parcial | rodar CPU; juiz se a chave validar |

## Protocolo de execução

1. **Inventário** — liste notebooks, células e o que cada uma mede. Marque as que só
   imprimem e as que chamam modelo/API.
2. **Checagem de ambiente** — Python, GPU/MPS, RAM, bibliotecas, modelos em cache.
3. **Checagem de segredo** — uma chamada mínima (`max_tokens=1`) para validar a chave.
   Se der 401/403, pare; não rode 30 células para descobrir no meio.
4. **Orçamento** — defina `max_calls`, custo máximo e tempo. Peça autorização antes de um
   lote pago.
5. **Execução isolada** — ambiente reproduzível, seed fixa, timeout por célula,
   stdout/stderr em log. Não execute células destrutivas (`rm`, `delete_collection`,
   `pip uninstall`) sem revisar.
6. **Captura** — salve cada saída relevante em `results/` (JSON/CSV/PNG), não só no
   output do notebook. Nomeie com data e condição.
7. **Reavaliação** — se o artefato tem respostas guardadas, reavalie com a função do
   próprio código; não confie no resumo pré-calculado.
8. **Etiquetagem** — atualize o guia/decision log; troque `[relatado]` por `[medido]`
   somente onde há artefato.
9. **Falha também é evidência** — registre o erro, o ambiente e o que faltou. Um
   “não rodou porque a GPU não suporta bitsandbytes” é mais útil que um número inventado.

## Evidence ledger

O registro mínimo por afirmação:

```markdown
| id | afirmação | valor | etiqueta | fonte | comando/célula | ambiente | data | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | int8 ocupa 55% da memória do fp16 | 4,11/7,49 GiB | [bancada] | results/bench.json | avaliar.py | A100, transformers 5.20 | 2026-12-05 | ok |
| E02 | few-shot sobe a fronteira para 14/14 | 14/14 | [medido] | results/v2.json | demo.ipynb#12 | gpt-4.1-mini, temp 0,5 | 2026-12-05 | ok |
| E03 | a solução reduz 40% do custo | — | [não medido] | — | — | — | — | falta baseline |
```

Campos que não podem faltar: **valor, etiqueta, fonte, data, status**. Se o status for
`falha`, diga o erro e o que faltou.

## O que nunca fazer

- Rodar um lote pago sem autorização e sem teto.
- Apresentar `assert` como resultado.
- Usar o resumo pré-calculado de uma bancada quando as respostas guardadas permitem
  reavaliar (o resumo pode estar com uma regra antiga).
- Rodar só a parte fácil e dizer “testei o notebook”.
- Copiar o número do slide para o guia sem `[relatado]`.
- Esconder que uma célula não rodou; a ausência é parte do resultado.
