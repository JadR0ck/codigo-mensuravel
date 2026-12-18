# Blueprint — a estrutura canônica

A ordem abaixo não é estética. Cada etapa produz a informação que a seguinte precisa:
sem dados, não há régua; sem régua, não há baseline; sem baseline, não há prova de ganho.
Adapte os nomes, preserve a dependência.

## 1. Esqueleto de notebook (demo)

```
[MD] # Aula N — Título
[MD] Problema, usuário, decisão que o sistema toma.
[MD] Roteiro: 0 setup · 1 dados · 2 harness · 3 baseline · 4 versões · 5 produção · 6 custo · 7 resumo

[CODE] 0.0 setup
       !python --version
       !pip install pacote==x.y.z --quiet
       import os; chave via Secrets/getpass
       MODELO = "modelo-2025-04-14"
       SEED = 42

[MD] ### 0.1 Dados
[CODE] carga; inspeção; contagens; exemplos; split

[MD] ### 0.2 Harness de avaliação
[CODE] normaliza(); avalia(); PLACAR = []
       # retorna só os erros, guarda tokens/custo

[MD] ### 1. Baseline (v0)
[CODE] prompt/solução mais simples; roda(); avalia("v0", saida)

[MD] ### 2. v1 — hipótese
[MD] O que muda e por quê.
[CODE] mudança única; avalia("v1", saida)

... v2..vn ...

[MD] ### 5. Endurecimento
[CODE] schema; validação; fallback; teste de injeção

[MD] ### 6. Custo
[CODE] tokens × preço × volume; tabela

[MD] ### 7. Fechamento
[MD] placar; 3–5 lições; o que não foi medido; próximo passo
```

### Regras de célula

- **Uma ideia por célula.** Se a célula tem setup, dado e avaliação, o aluno não sabe
  onde olhar quando quebra.
- **Markdown antes de código.** A pergunta orientadora vem antes da implementação.
- **Saída visível.** Toda célula que mede imprime um placar ou uma tabela; não deixe o
  resultado só num objeto.
- **Nada de chave em texto.** `userdata.get` no Colab; `getpass` ou `.env` fora.
- **Versões fixas.** `==` em toda biblioteca que afeta o resultado.
- **`assert` com mensagem.** O erro deve dizer o que era esperado e o que veio.

## 1.1 Variante — classificação generativa (LLM/SLM)

Para taxonomia fechada com saída JSON, preserve o esqueleto e acrescente:

- **Split em três:** `df_train` (prompt/treino), `df_val` (escolha da configuração) e
  `df_test` (confirmação, uma vez). Se o enunciado só der dois, separe 20% do treino.
- **Escada de hipóteses:** E1 zero-shot → E2 +definições → E3 +contexto → E4 +few-shot →
  E5 +rótulo do cliente → E6 modelo menor. Uma mudança por degrau.
- **Schema fechado:** JSON Schema com `enum`/`strict` + validação local; `analise` antes
  de `classe` é heurística, não CoT garantido.
- **Avaliação com duas colunas:** acurácia (com IC95) e JSON válido. F1 macro, relatório
  por classe e matriz de confusão entram porque a média esconde a fronteira.
- **Repetições:** 3 rodadas com `temperature=0` para medir o não determinismo; reporte
  média/min/max.
- **Baseline de negócio:** a regra atual (ex.: rótulo do cliente) medida no mesmo
  conjunto; sem ela, “96%” não significa nada.
- **Custo por chamado:** tokens, latência e US$/1.000 na mesma tabela; few-shot grande
  sem cache pode inverter o trade-off.
- **Seção final:** autocontida, sem `assert` de chave, com fallback determinístico e
  smoke test de 5 casos.

O detalhe está em `references/playbooks/classificacao-generativa.md`.

## 2. Esqueleto de desafio/laboratório

O laboratório é uma demo com partes em branco. A estrutura é a mesma; mudam as células.

```
[MD] Caso de uso e critério de sucesso
[MD] Como funciona: etapas, variáveis que os testes usam, regras do jogo
[CODE] 0. Setup pronto
[CODE] 1. Etapa com "# SUA CÉLULA AQUI" + "💡 Confira"
[CODE] Verificação pronta (assert) — não alterar
...
[MD] Conclusão: perguntas para o aluno responder
[MD] Extra opcional
```

Regras:

- A célula de verificação só depende de **nomes combinados** (tabela no início). Se o
  aluno usar outro nome, ele iguala antes de rodar.
- O `assert` verifica a **forma** e o **resultado mínimo**, não a implementação.
- O enunciado diz **o que** medir, não **como**; o aluno escolhe o caminho.
- Cada etapa tem uma dica que aponta para a seção da demo, não a resposta.
- O critério de aceite é explícito: "pelo menos 6 de 7", "89 de 90 campos", "US$ 50/mês".

## 3. Esqueleto de script de produção

```
0. Configuração       settings, segredos, logging
1. Contrato           schemas de entrada/saída, validação
2. Dados              loaders, cache, versionamento
3. Núcleo             função pura que recebe dados e devolve resultado
4. Avaliação          harness reutilizável, dataset de teste
5. Operação           retry, timeout, fallback, limite
6. Observabilidade    trace por execução, tokens, custo, latência
7. Testes             unitário do núcleo + integração do fluxo
```

Em produção, o harness de avaliação não é opcional: é o que permite trocar modelo,
prompt ou índice sem apostar.

## 4. Templates de célula

### 4.1 Setup

```python
# Versões fixas: o notebook precisa rodar igual em qualquer data.
!pip install langchain==1.2.12 langchain-core==1.2.21 --quiet

import os
from getpass import getpass

try:
    from google.colab import userdata
    os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")
except Exception:
    if not os.environ.get("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = getpass("Cole a sua OPENAI_API_KEY: ")

MODELO = "gpt-4.1-mini-2025-04-14"
SEED = 42
```

### 4.2 Harness

```python
import math
from sklearn.metrics import accuracy_score, f1_score

def normaliza(texto):
    """Limpa a saída antes de comparar; não esconde erro de formato."""
    return texto.strip().strip("`").rstrip(".").lower()

def wilson(acertos, n, z=1.96):
    """IC95 para proporção; obrigatório quando n é pequeno."""
    if n == 0:
        return (0.0, 0.0)
    p = acertos / n
    den = 1 + z**2 / n
    centro = (p + z**2 / (2 * n)) / den
    meia = z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))

PLACAR = []

def avalia(versao, saidas, extrai=normaliza):
    """Compara com o gabarito, imprime os erros e guarda a linha do placar."""
    textos = [s.content if hasattr(s, "content") else s for s in saidas]
    df = pd.DataFrame(DADOS)[["id", "gold", "fronteira"]]
    df["previsto"] = [extrai(t) for t in textos]
    df["acertou"] = df["previsto"] == df["gold"]

    acertos = int(df.acertou.sum())
    lo, hi = wilson(acertos, len(df))
    linha = {
        "versão": versao,
        "válidas": f"{df.previsto.isin(CATEGORIAS).sum()}/{len(df)}",
        "acertos": f"{acertos}/{len(df)}",
        "acurácia": round(accuracy_score(df.gold, df.previsto), 4),
        "IC95": f"{lo:.3f}–{hi:.3f}",
        "F1 macro": round(f1_score(df.gold, df.previsto, average="macro",
                                   labels=CATEGORIAS, zero_division=0), 4),
        "fronteira": f"{df[df.fronteira].acertou.sum()}/{df.fronteira.sum()}",
    }
    if hasattr(saidas[0], "usage_metadata"):
        linha["tokens_entrada"] = round(sum(s.usage_metadata["input_tokens"] for s in saidas) / len(saidas))
        linha["tokens_saida"] = round(sum(s.usage_metadata["output_tokens"] for s in saidas) / len(saidas))
    PLACAR.append(linha)
    print(linha)
    return df[~df.acertou]
```

`válidas` (formato) e `acertos` (conteúdo) são colunas diferentes de propósito. Um modelo
que devolve JSON válido e classe errada falha de outro jeito — e o conserto é outro.

### 4.3 Baseline

```python
prompt_v0 = ChatPromptTemplate.from_messages([
    ("system", "Você analisa o texto."),
    ("human", "{texto}"),
])
saidas_v0 = roda(prompt_v0)
avalia("v0 · ingênuo", saidas_v0)
```

### 4.4 Iteração

```python
# Hipótese: exemplos de fronteira reduzem o erro nos casos ambíguos.
prompt_v1 = ...  # uma mudança só
saidas_v1 = roda(prompt_v1)
avalia("v1 · few-shot", saidas_v1)
```

### 4.5 Verificação de desafio

```python
assert len(pedacos) == 16, f"{plano}: eram esperados 16 pedaços, vieram {len(pedacos)}"
assert "1.1  Objeto" in TEXTO, "Os dois espaços do título sumiram; reveja a limpeza."
```

## 5. O que cada seção precisa provar

| Seção | Prova que ela deixa |
| --- | --- |
| Setup | o ambiente é reproduzível e a chave não vaza |
| Dados | o conjunto tem tamanho, distribuição e gabarito conhecidos |
| Harness | a métrica é a mesma para todas as versões, e o formato é medido à parte |
| Baseline | existe um piso contra o qual comparar |
| Iterações | cada mudança tem hipótese, resultado e leitura |
| Validação | a configuração foi escolhida fora do teste |
| Robustez | a conclusão sobrevive a 3 rodadas e ao intervalo de confiança |
| Endurecimento | falha esperada vira fallback, não exceção |
| Custo | qualidade e preço aparecem juntos |
| Fechamento | o leitor sabe o que fazer com o resultado |

## 6. Adaptando para outro case

Troque o domínio, preserve a espinha:

| Peça | AutoProtege | Generative Models | Classificação (QuantumCommerce) | Seu case |
| --- | --- | --- | --- | --- |
| Problema | triagem de sinistro | extração de contrato | triagem de chamado | ... |
| Dado | 20 avisos + manual | 321 documentos + referência | 200 chamados, 7 classes | ... |
| Régua | categoria exata | campos corretos / F1 | acurácia + F1 macro + JSON válido | ... |
| Baseline | prompt vago | modelo base sem ajuste | rótulo do cliente (63,3%) | ... |
| Versões | ICIO → few-shot → CoT | 16 bits → 8 bits → 4 bits | E1..E6 + QLoRA | ... |
| Custo | tokens/aviso | VRAM + tokens/s + US$/mês | tokens/chamado + T4/hora | ... |
| Produção | validação + fallback | limiar + volume de equilíbrio | schema + fila humana + fallback | ... |

Números do caso QuantumCommerce são `[relatado]` do notebook 2; a régua e a estrutura
valem para qualquer classificação com taxonomia fechada.

O que **não** muda: separar exemplos de avaliação, medir a baseline, registrar decisões
e não inventar número.
