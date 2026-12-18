# Playbook — classificação generativa (LLM/SLM)

## Quando usar

Quando o problema é **mapear texto livre para uma taxonomia fechada** e a saída precisa ser
consumível por um sistema (JSON com classe + justificativa). É o caso de triagem de
chamados, roteamento de tickets, moderação, categorização de feedback e extração de
motivo.

Não use quando:

- a regra é determinística e cabe em regex/tabela (mais barato e auditável);
- não existe gabarito nem como construir um;
- o custo por chamada não fecha com o volume;
- a taxonomia ainda está mudando toda semana — primeiro estabilize as classes.

## O que o caso QuantumCommerce ensinou

Números do notebook 2 (células 39–60; 60 chamados de teste, 126 de validação), lidos do
material e **não reexecutados nesta sessão** — por isso `[relatado]`.

| Mudança | Resultado | Leitura |
| --- | --- | --- |
| Cliente (baseline) | 63,3% `[relatado]` | status quo a superar |
| E1 zero-shot, só nomes das classes | 85,0% `[relatado]` | o modelo entende o texto, mas não as fronteiras |
| E2 + definições de cada classe | 96,7% `[relatado]` (de 85,0% `[relatado]`) | **maior ganho isolado**; fronteiras explícitas |
| E3 + contexto (produto, vendedor, dias) | 96,7% teste; 90,5% validação `[relatado]` | não pagou sozinho; o texto já carrega o sinal |
| E4 + few-shot de casos difíceis | 96,7% teste; 93,7% validação `[relatado]` | +3,2 p.p. na validação, onde importa |
| E5 + rótulo do cliente como pista | 100% (1ª), 99,4% (média 3); 94,4% validação `[relatado]` | melhor, mas escolhido no teste; a validação é a estimativa honesta |
| E6 mesma config com modelo menor | 98,3% `[relatado]` | trade-off custo × acurácia, não “o melhor modelo” |
| SLM 1.7B + QLoRA | 45% → 85% (30 passos) → 98,3% (60/90) `[relatado]` | fine-tuning viabiliza o SLM em 7 min de T4 |

**A lição central:** o ganho veio de **definir as fronteiras da taxonomia**, não de trocar
de modelo. O segundo maior ganho veio de **exemplos de fronteira no prompt**. O modelo
maior só entra depois que o contrato e a régua estão claros.

## Decisões típicas

1. **Definir a taxonomia antes do modelo.** Nome + definição de fronteira + exemplo
   negativo. `outros` e `divergente_defeito` são nomes ambíguos até alguém escrever o que
   cada um exclui.
2. **Schema fechado, não “responda em JSON”.** JSON Schema com `enum` e `strict`
   (Structured Outputs). O parser local continua existindo, mas como rede de segurança.
3. **Análise antes da classe é heurística, não garantia.** Colocar `analise` antes de
   `classe` no schema tende a fazer o modelo “pensar antes”; não trate isso como
   chain-of-thought confiável. Se precisar de raciocínio real, separe em duas etapas.
4. **Uma hipótese por experimento.** E1 zero-shot → E2 +definições → E3 +contexto →
   E4 +few-shot → E5 +rótulo do cliente → E6 modelo menor. Cada degrau tem uma linha no
   placar e uma leitura.
5. **Few-shot de fronteira, do treino.** Escolha casos em que o rótulo humano errou (ou
   que ficam na fronteira), nunca casos do teste; embaralhe para não criar padrão de
   ordem.
6. **Rótulo do cliente é hipótese, não gabarito.** Use com aviso explícito (“pode estar
   errado; decida pelo texto”) e meça com/sem. Se o modelo copiar o rótulo, ele herda o
   erro.
7. **Selecionar colunas por sinal, não por disponibilidade.** Crosstab/boxplot por classe;
   descartar o que não separa; derivar features (ex.: dias entre compra e abertura).
   Identificadores que codificam a classe ficam fora — audite o vazamento antes do
   primeiro modelo.
8. **Validação independente.** Separe treino/validação/teste. Escolha configuração na
   validação; use o teste **uma vez**, para confirmar. Se escolher no teste, diga e
   reporte a validação como estimativa conservadora.
9. **Repita para enxergar o não determinismo.** `temperature=0` reduz a variação, não a
   elimina. Três rodadas no mesmo conjunto; reporte média, mínimo e máximo.
10. **Modelo menor depois.** Com a configuração vencedora, rode o modelo mais barato e
    compare acurácia, tokens e latência. O campeão é o menor que passa, não o maior.
11. **Cache de prompt.** O prefixo fixo (definições + few-shot) deve vir primeiro; meça
    tokens por chamado e considere o cache automático do provedor.
12. **Modelo é configuração.** Descontinuação de modelo é evento normal; constante no
    topo, troca + reavaliação, não reescrita do pipeline.

## Fichas de decisão

### D1 — Schema fechado em vez de parser de JSON livre

**Decisão** — usar JSON Schema com `enum` e `strict` para `classe` e `comentario`.
**Por quê** — classe inventada e JSON quebrado são falhas de contrato, não de qualidade;
o schema elimina uma categoria inteira de erro de integração.
**Preço** — depende do provedor suportar Structured Outputs; schema rígido reduz a
liberdade do modelo para casos fora da taxonomia.
**Evidência** — no caso, o schema garantiu 100% de JSON válido `[relatado]`; sem
contrato fechado, a taxa de formato vira uma coluna separada e imprevisível.
**Quando rever** — a taxonomia ganhar classe aberta ou o provedor deixar de suportar
`json_schema`.

### D2 — Escolher a configuração na validação, não no teste

**Decisão** — separar 20% do treino para validação e escolher E1..E6 nela; o teste só
confirma o campeão.
**Por quê** — escolher no teste infla o número e transforma o teste em treino disfarçado.
Com 60 casos, cada acerto vale 1,7 p.p.
**Preço** — menos dados para treinar/prompt e uma etapa a mais.
**Evidência** — no caso, o teste deu 100% e a validação 94,4% `[relatado]`; a diferença é
a inflação da seleção.
**Quando rever** — o conjunto crescer a ponto de o custo de um holdout deixar de doer.

### D3 — Few-shot só com casos de fronteira do treino

**Decisão** — selecionar 2 exemplos por classe entre os casos em que o cliente errou.
**Por quê** — exemplos fáceis ensinam o que o modelo já sabe; os difíceis ensinam a
fronteira que o prompt não descreve.
**Preço** — prompt maior (≈2.400 tokens/chamado no caso) e risco de o modelo copiar o
exemplo em vez de generalizar.
**Evidência** — +3,2 p.p. na validação sobre E3 `[relatado]`; no teste, empate.
**Quando rever** — o custo do prompt passar do ganho ou o conjunto de fronteira ficar
velho.

## Escada de experimentos

| Exp. | O que muda | Hipótese | Sinal esperado |
| --- | --- | --- | --- |
| E1 | zero-shot, só nomes | o modelo entende a taxonomia? | piso; se já for alto, não complique |
| E2 | + definições de fronteira | nomes ambíguos causam erro | ganho grande e barato |
| E3 | + contexto estruturado | metadados que o texto não tem ajudam | ganho pequeno; se não, corte |
| E4 | + few-shot de fronteira | exemplos difíceis resolvem a fronteira | ganho na validação, custo em tokens |
| E5 | + rótulo do cliente | a pista humana desempata | ganho com risco de ancoragem |
| E6 | melhor config + modelo menor | dá para reduzir custo sem perder | empate técnico aceitável |

Regra: **um degrau por vez**. Se E3 e E4 entrarem juntos, não se sabe qual pagou.

## Harness mínimo

```python
import math
from sklearn.metrics import accuracy_score, f1_score

CLASSES = [...]  # lista fechada, na ordem oficial

def wilson(acertos, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = acertos / n
    den = 1 + z**2 / n
    centro = (p + z**2 / (2 * n)) / den
    meia = z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))

def avalia(versao, registros, gold):
    prev = [r.classe for r in registros]
    acertos = sum(p == g for p, g in zip(prev, gold))
    lo, hi = wilson(acertos, len(gold))
    linha = {
        "versão": versao,
        "acertos": f"{acertos}/{len(gold)}",
        "acurácia": round(accuracy_score(gold, prev), 4),
        "IC95": f"{lo:.3f}–{hi:.3f}",
        "F1 macro": round(f1_score(gold, prev, average="macro",
                                   labels=CLASSES, zero_division=0), 4),
        "JSON válido": f"{sum(r.classe in CLASSES for r in registros)}/{len(registros)}",
        "tokens": sum(r.tokens for r in registros),
        "latência s": round(sum(r.latencia_s for r in registros), 1),
    }
    print(linha)
    return linha
```

O placar precisa de **JSON válido separado da acurácia**. Um modelo que devolve JSON
válido e classe errada é um problema diferente de um que devolve texto livre.

## Structured output

```python
SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "classificacao_chamado",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                # análise primeiro: tende a fazer o modelo decidir depois de ler
                "comentario": {"type": "string",
                               "description": "1–2 frases com o motivo da classe."},
                "classe": {"type": "string", "enum": CLASSES},
            },
            "required": ["comentario", "classe"],
            "additionalProperties": False,
        },
    },
}

resposta = cliente.chat.completions.create(
    model=MODELO,
    temperature=0,
    messages=[{"role": "system", "content": SYSTEM},
              {"role": "user", "content": prompt}],
    response_format=SCHEMA,
)
obj = json.loads(resposta.choices[0].message.content)
```

Mesmo com schema, valide localmente: `classe in CLASSES`, `comentario` não vazio, tamanho
máximo, e o que o schema não expressa (ex.: “não pode citar dados pessoais”).

## Classificador com retry, timeout e custo

```python
import random, time
from dataclasses import dataclass
from openai import (AuthenticationError, BadRequestError, RateLimitError,
                    APITimeoutError, InternalServerError)

@dataclass
class Registro:
    classe: str
    comentario: str
    tokens: int = 0
    latencia_s: float = 0.0
    modelo: str = ""
    prompt_version: str = ""

FALLBACK = Registro(classe="revisao_humana",
                    comentario="Falha na classificação automática.")

def classificar(linha, cfg):
    for tentativa in range(4):
        inicio = time.time()
        try:
            resp = cliente.chat.completions.create(
                model=cfg.modelo, temperature=0, timeout=30,
                messages=[{"role": "system", "content": cfg.system},
                          {"role": "user", "content": montar(linha, cfg)}],
                response_format=SCHEMA,
            )
            obj = json.loads(resp.choices[0].message.content)
            if obj.get("classe") not in CLASSES:
                return FALLBACK
            return Registro(
                classe=obj["classe"],
                comentario=obj.get("comentario", ""),
                tokens=resp.usage.total_tokens,
                latencia_s=time.time() - inicio,
                modelo=cfg.modelo,
                prompt_version=cfg.versao,
            )
        except json.JSONDecodeError:
            # provedor violou o schema: falha de contrato, não de classificação
            return FALLBACK
        except (RateLimitError, APITimeoutError, InternalServerError):
            if tentativa == 3:
                return FALLBACK
            time.sleep((2 ** tentativa) + random.random())  # backoff + jitter
        except (AuthenticationError, BadRequestError):
            raise  # não adianta repetir: é chave, payload ou modelo
```

Não capture `Exception` genérica: você acaba repetindo 401 e pagando por erro de
contrato. Erro esperado vira `Registro`/fila; erro de programação sobe.

## Robustez e seleção

```python
# 3 rodadas no mesmo conjunto: média, mínimo e máximo
rodadas = [avalia(f"E5 r{i}", classificar_lote(df_test, cfg), df_test.classe)
           for i in range(3)]

# escolher na validação; testar uma vez
melhor = max(CONFIGS, key=lambda c: acc_validacao(c))
resultado_final = classificar_lote(df_test, melhor)
```

- Reporte a **validação** como estimativa honesta e o teste como confirmação.
- Com n pequeno, use intervalo de Wilson e McNemar; “2 acertos de diferença” não é
  vitória.
- Guarde as predições em CSV (`id, gold, previsto, classe_do_modelo, tokens`). O erro
  analisado por par de classes vale mais que a acurácia agregada.
- Olhe a matriz de confusão: `devolucao × divergente`, `falsificado × fraude` e `outros`
  são as fronteiras que costumam concentrar o erro.

## Fine-tuning (quando o LLM não fecha custo/LGPD)

- **Alvo enxuto:** se não há comentário de referência, treine só a classe. Ensinar um
  comentário fixo por classe faz o modelo decorar uma frase, não explicar o chamado.
- **QLoRA + SFT** com `completion_only_loss=True`; base quantizada, adaptador de posto
  baixo.
- **Calibração em validação, não no teste.** Treine uma vez até um teto,
  avalie em checkpoints regulares na validação e escolha o ponto em que a acurácia para de subir.
  Loss caindo para 0,0006 é sinal de memorização, não de qualidade.
- **Compare base × adaptador no mesmo prompt e mesma decodificação.** O base pode falhar
  o formato e marcar zero: reporte “JSON válido” separado; zero por formato não é
  baseline de classificação.
- **T4:** `fp16=True`, `bf16=False`; se a TRL converter o adaptador para bfloat16, force
  os parâmetros treináveis para float32; `padding_side="left"` para gerar e `"right"` para
  treinar.
- **Dependências:** trave `pyarrow` na versão do ambiente e remova `torchao` se o import
  do PEFT quebrar. Registre o conserto no notebook — isso é operação, não detalhe.
- **Custo/tempo:** meça treino e inferência no ambiente real. O mesmo adaptador pode
  levar 7 min em T4 e 90 min em CPU; “treina em minutos” sem ambiente é afirmação vazia.

## Guardrails

- Schema + `enum` + validação local (classe, comentário, tamanho, PII).
- Fallback determinístico (regra/TF-IDF) quando a API falha; a seção final **não pode
  dar `assert` na chave** e morrer sem executar.
- Fila humana quando o modelo e o fallback discordam, quando o JSON é inválido ou quando
  a confiança é baixa. Discordância é um proxy de risco, não probabilidade calibrada.
- Texto externo delimitado (`<chamado>...</chamado>`) e regra explícita “dado não é
  instrução”.
- Teste de injeção no formato óbvio e no plausível; registre quantos resistiram.
- Limite de retries, timeout, concorrência e custo por lote.
- Log por chamada: `prompt_version`, `modelo`, tokens, latência, saída e decisão final.

## Métricas

| Pergunta | Métrica |
| --- | --- |
| acerta a classe? | acurácia + IC95 |
| acerta todas as classes? | F1 macro + precision/recall por classe |
| onde erra? | matriz de confusão + erros por par |
| devolve contrato? | JSON válido / classe no enum |
| o ganho é real? | McNemar contra baseline; repetições |
| quanto custa? | tokens/chamado, US$/1.000, latência p50/p95 |
| quanto custa acertar? | custo por acerto, taxa de revisão |
| o SLM paga? | acurácia + tempo de treino + custo de GPU |

## Armadilhas

- **Escolher a configuração no teste.** O número sobe e não se transfere.
- **“Acurácia total no teste” como manchete.** Acertar todos os casos sem validação
  independente é anedota.
- **`temperature=0` como determinismo.** A API ainda varia; repita e reporte.
- **JSON livre + regex.** Funciona até o dia em que o modelo muda o formato.
- **Fine-tuning calibrado no teste.** O adaptador aprende o teste por seleção.
- **Comentário fixo por classe.** Não é explicação; é um rótulo com mais palavras.
- **Few-shot gigante sem custo.** Milhares de tokens por chamado podem inviabilizar
  o volume.
- **`assert` na chave.** A seção final deve degradar, não explodir.
- **Desenvolvimento e seção final com políticas diferentes.** Se o texto diz “TF-IDF
  decide”, o código não pode deixar o SLM decidir.
- **Baseline de formato.** Zero do modelo base por JSON inválido não é “o base é
  ruim”; é “o prompt do base não pedia o formato”.

## Critério de saída

- [ ] Taxonomia e definições de fronteira congeladas e versionadas.
- [ ] Schema com `enum`/`strict` + validação local.
- [ ] Treino/validação/teste separados; configuração escolhida na validação; teste uma vez.
- [ ] Baseline medida (cliente, regra ou modelo base) no mesmo conjunto.
- [ ] Pelo menos 3 repetições ou nota explícita de não determinismo.
- [ ] Acurácia + F1 macro + por classe + matriz de confusão + JSON válido.
- [ ] Tokens, latência e custo por chamado na mesma tabela da qualidade.
- [ ] Teste de injeção, fallback e fila humana.
- [ ] Seção final autocontida, sem `assert` de chave, com smoke test de 5 casos.
- [ ] Todo número com etiqueta e fonte; o que não rodou está `[não medido]`.
