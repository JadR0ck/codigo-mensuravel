---
name: codigo-mensuravel
description: Use this skill whenever the user asks to build, structure, review or document LLM/ML/data code as a measured, decision-driven artifact — notebooks and demos with baseline, incremental versions, evaluation harness, cost, guardrails and decision cards. Triggers: "criar demo", "estruturar notebook", "padrão da disciplina", "código que ensina decisões", "medir prompt", "avaliar RAG", "revisar código de IA", "transformar código em guia/PDF", "rodar os notebooks", "pegar o resultado", "atualizar o guia", "fine-tuning", "avaliação de modelo", "escolher modelo", "quantização", "métricas de resposta". Also use when a demo needs to become a production decision: latency, cost, fallback, tracing, limits. Covers production agents: function calling, tool schema, allowed flag and permissions, denials and fallbacks, retries, token/cost budgets, max steps, memory lifecycle, gaps/source, multimodal prompt injection and human-in-the-loop. Applies to Knowledge Management, Generative Models, RAG, agents, fine-tuning and classical ML.
metadata:
  version: 1.4.0
---

# Código mensurável

Esta skill transforma código de IA em um **artefato que ensina e se defende**: cada
decisão tem uma razão, cada afirmação tem uma evidência, e cada versão tem um placar.
Ela nasceu dos notebooks da disciplina (AutoProtege e Generative Models), mas o método
serve a qualquer demo de LLM, RAG, agentes, fine-tuning ou ML clássico.

O princípio central: **não existe "melhor" sem uma régua**. O trabalho não é só fazer
rodar; é mostrar o que mudou, quanto custou e por que a escolha se sustenta.

> **Host sem suporte a skills?** Use `AGENTS.md` como entrada genérica e `PROMPT.md` como
> versão compacta. `PORTABILITY.md` traz receitas para Cursor, Copilot, agente customizado
> e uso humano.

## O que a skill entrega

Dependendo do pedido, um de cinco resultados — ou uma combinação:

| Modo | Quando | Entrega |
| --- | --- | --- |
| **build** | "crie uma demo", "estrutura esse notebook" | código + harness de avaliação + placar + decision log |
| **review** | "revise esse código", "está no padrão?" | achados priorizados com arquivo:linha + plano de correção |
| **document** | "transforme em guia/PDF", "explique as decisões" | guia comentado com trechos, fichas e evidências |
| **test** | "rode os notebooks", "pegue o resultado e acrescente" | execução viável + artefatos + evidence ledger + o que não rodou |
| **enrich** | "atualize o guia com esses resultados" | guia revisado, números trocados com etiqueta e changelog |

Não comece a escrever código antes de saber qual problema, qual métrica e qual dado
definem sucesso. Se o pedido não trouxer isso, pergunte o mínimo — não invente.

## Postura inegociável

- **Nenhum número inventado.** Use a etiqueta certa: `[medido]` (rodado agora, com
  artefato), `[relatado]` (texto do material), `[critério]` (`assert`/limiar),
  `[bancada]` (artefato anterior reavaliado), `[estimado]` (cálculo com hipóteses) ou
  `[não medido]`. A hierarquia está em `references/evidence.md`.
- **Teste antes de prometer.** Se o ambiente não tem GPU, chave válida ou orçamento,
  diga o que não roda. Uma célula que não executou é um resultado, não um detalhe.
- **Nenhuma técnica sem teste.** Few-shot, CoT, RAG, fine-tuning, quantização e poda
  entram com uma linha no placar e uma coluna de custo.
- **Uma variável por vez.** Se duas coisas mudaram entre versões, o ganho não é
  atribuível.
- **Dado não é instrução.** Texto de usuário, documento, resultado de tool e página de
  PDF entram delimitados e declarados como dado.
- **O menor componente que passa.** Modelo, vetor, K, prompt e número de passos são
  escolhidos pelo menor custo que preserva o resultado — não pelo ranking.
- **Demo não é produção.** Se o código vai ser usado por pessoas, diga o que falta:
  autenticação, limite, fallback, trace, custo por pergunta.
- **O modelo propõe; a aplicação autoriza e executa.** Permissão (`allowed`), schema e
  validação são código determinístico; o modelo nunca executa ferramenta nem concede
  a si mesmo permissão.
- **Lacuna é resposta.** "Não sei", `partial`, `missing_information` e divergência
  preservada valem mais do que um dado inventado; todo fato tem `source`.

## Contrato de qualidade

Antes de entregar, responda sim/não. Um "não" crítico bloqueia a entrega.

| Portão | Pergunta |
| --- | --- |
| Problema | O código resolve um problema nomeado, para um usuário nomeado? |
| Régua | Existe conjunto de avaliação com gabarito, separado dos exemplos do prompt? |
| Baseline | Existe uma versão ingênua medida (v0) para comparar? |
| Validação | A configuração foi escolhida fora do teste, e o teste rodou uma vez? |
| Formato | JSON válido é medido em coluna separada da acurácia? |
| Evidência | Cada acerto/erro/custo citado aponta para uma saída, tabela ou assert? |
| Custo | Tokens, latência ou memória foram medidos junto com a qualidade? |
| Segurança | O que vem de fora está delimitado; há validação e fallback? |
| Permissão | A flag `allowed`/permissão é validada pela aplicação antes de qualquer efeito colateral? |
| Lacunas | O sistema sabe e informa o que não sabe, preserva divergência e cita `source` sem fabricar? |
| Reversão | Dá para voltar à versão anterior sem reescrever o sistema? |
| Explicação | Uma pessoa de fora entende por que cada escolha foi feita? |

## Modo build

Siga a ordem. Cada etapa termina com algo que a próxima pode usar.

### 0. Intake (5 perguntas)

1. Qual problema e para quem?
2. Qual é a decisão que o sistema toma (categoria, texto, extração, ranking)?
3. Qual dado existe hoje e qual é o gabarito?
4. Qual métrica importa para o negócio? Qual o custo aceitável?
5. Onde isso vai rodar: notebook de aula, script, API, produção?

Se o usuário não souber a métrica, proponha uma e peça confirmação. Não avance com
"qualidade" genérica.

### 1. Contrato de avaliação

Antes do prompt, do modelo ou do índice:

- separe **desenvolvimento** (exemplos do prompt) de **avaliação** (casos com gabarito);
- separe também uma **validação** para escolher a configuração; o teste roda uma vez;
- inclua casos fáceis, de fronteira e negativos (fora do acervo, ambíguos);
- defina a normalização da saída e a régua (exata, contém, F1, LLM juiz);
- meça o **formato** (JSON válido) separado da **classe** (acurácia);
- meça a **linha de base** e guarde o placar com tokens/custo.

O harness é código de primeira classe: função `avalia`, `PLACAR`, tabela de erros. Ele
não é um apêndice do notebook.

### 2. Esqueleto canônico

Use a ordem de `references/blueprint.md`:

```
0. Setup reproduzível     versões fixas, chaves, seeds, modelo
1. Dados                  carga, inspeção, splits, metadados
2. Harness                normalização, métrica, placar, erros
3. Baseline (v0)          solução ingênua, medida
4. Iterações (v1..vn)     uma mudança por versão, com hipótese
5. Endurecimento          schema, validação, fallback, guardrails
6. Custo e produção       tokens, latência, memória, limites
7. Fechamento             placar final, decisões, o que não foi medido
```

Para um laboratório/desafio, marque as células do aluno com `# SUA VEZ` e deixe as
células de verificação com `assert` e mensagem de erro útil.

### 3. Baseline primeiro

A v0 deve ser a solução mais simples que funciona — mesmo que erre. Ela é a prova de
que a técnica seguinte valeu. Sem v0, o ganho é opinião.

### 4. Iterações com hipótese

Cada versão tem:

- **hipótese** — "few-shot melhora os casos de fronteira";
- **mudança única** — o que entrou ou saiu;
- **resultado** — a linha nova no placar;
- **leitura** — ganhou, perdeu ou empatou, e por quê.

Se a técnica não pagar o custo, diga isso e mantenha a versão anterior. O guia não
precisa defender todas as técnicas.

### 5. Endurecimento

- schema de saída com opções fechadas (`Literal`, enum);
- validação do que o schema não expressa;
- fallback seguro (na dúvida, revisão humana);
- delimitação de texto externo e regra "dado não é instrução";
- teste de injeção no formato óbvio e no plausível;
- erro como dado (log/trace), não exceção que derruba o lote.

### 5.1 Quando o artefato é um agente

Se o modelo escolhe ferramentas, mantém memória ou escreve em sistemas, leia
`references/playbooks/agentes.md` (e `multimodal.md` se houver imagem/vídeo/áudio). O
mínimo:

- ferramenta é função Python com descrição, schema fechado, efeito colateral declarado e
  validação determinística antes/depois;
- o modelo propõe; a aplicação valida argumentos, origem e permissão (`allowed`/`allow`)
  e só então executa; exposição restritiva por padrão;
- negação de acesso não é erro de dado: sem retry, recusa explícita, fallback validado
  (ex.: chamado/autorização) ou parada controlada;
- loop com estado (`messages`, `status`, `steps`, tokens), roteador `if/else`, tetos
  baixos de passos/chamadas/tokens/tempo e contagem de custos fantasma;
- retry só para falha transiente, com teto/timer no estado; escrita idempotente;
- memória curta/longa com seleção, `source`, dono e validade padrão de 30 dias;
- lacunas explícitas (`partial`, `missing_information`, "não sei"), divergência
  preservada e `source` por fato;
- mídia salva/rastreada (M1, M2) antes do modelo; texto em imagem é dado; analista
  visual não decide; escrita/alto impacto sempre com HITL versionado.

O template executável está em `assets/agent_guardrails.py`.

### 6. Custo e produção

Meça e reporte:

- tokens de entrada e saída por chamada;
- custo por execução e projeção mensal;
- latência p50/p95 ou tempo de indexação;
- memória/VRAM quando o modelo for local;
- número de chamadas por pergunta e uso de tools.

Se for produção, acrescente: autenticação, limite por usuário, trace por pergunta,
métrica de erro e avaliação do usuário.

### 7. Fechamento

Termine com:

- tabela de versões e resultados;
- 3–5 lições que mudam uma decisão futura;
- o que não foi medido e por quê;
- próximo passo natural (outra aula, outro dado, outra restrição).

## Fichas de decisão

Toda escolha não óbvia vira uma ficha. O formato é curto de propósito: se não cabe em
quatro movimentos, talvez não seja uma decisão, seja uma explicação.

```markdown
### D3.4 — Filtrar por metadado antes do ranking

**Decisão** — aplicar `{"plano": {"$eq": plano}}` no `search_kwargs`.
**Por quê** — o plano não está no texto; sem pré-filtro, os K melhores podem ser de
outro contrato e o filtro posterior fica sem candidatos.
**Preço** — o índice precisa suportar filtro eficiente; um filtro muito seletivo pode
exigir estratégia híbrida.
**Evidência** — vazamento de busca 1,00 → 0,00; MRR 0,51 → 0,67 `[medido]`.
**Quando rever** — o acervo crescer ou o filtro reduzir candidatos demais.
```

Regras:

- **Decisão** começa com um verbo: usar, separar, limitar, trocar, manter.
- **Por quê** explica o mecanismo, não repete a decisão.
- **Preço** é obrigatório: tokens, latência, complexidade, risco residual.
- **Evidência** usa uma das tags: `[medido]`, `[relatado]`, `[estimado]`,
  `[não medido]`.
- **Quando rever** é o sinal de que o contexto mudou.

Num guia, 1 ficha a cada 1–2 blocos de código é um bom ritmo. Num código de produção,
basta um `DECISIONS.md` com as escolhas que alguém questionaria.

Classifique as fichas pelas categorias de `references/decision-rubric.md`: dados,
avaliação, prompt, modelo, recuperação, schema, segurança, custo, operação, agentes.
Isso ajuda a achar buracos ("não há nenhuma decisão sobre segurança").

## Modo test

Quando o pedido for "rode os notebooks e traga os resultados":

1. **Triagem** — para cada notebook/célula, registre runtime (CPU/MPS/CUDA/API), segredo
   necessário, tempo e custo. Use a matriz de `references/evidence.md`.
2. **Checagem de chave** — uma chamada mínima (`max_tokens=1`). Se der 401/403, pare e
   avise; não descubra no meio de 30 células.
3. **Orçamento** — defina `max_calls`, custo e tempo. Peça autorização antes de um lote
   pago. Cacheie o que já foi executado.
4. **Execução** — ambiente isolado, seed fixa, timeout por célula, stdout/stderr em log.
   Não rode célula destrutiva (`rm`, `delete_collection`, `pip uninstall`) sem revisar.
5. **Captura** — salve saídas em `results/` (JSON/CSV/PNG), não só no output do notebook.
   Se houver respostas guardadas, reavalie com a função do código; não confie no resumo
   pré-calculado.
6. **Etiquetagem** — preencha o evidence ledger; troque `[relatado]` por `[medido]`
   somente onde há artefato. O que não rodou vira `[não medido]` com o motivo exato
   (sem GPU, chave inválida, custo, dependência).
7. **Entrega** — resumo do que rodou, artefatos, o que não rodou e o impacto no guia.

Saída mínima:

```markdown
| Notebook | Rodou? | Artefato | Etiqueta | Observação |
| --- | --- | --- | --- | --- |
| 6.1 métricas | CPU sim; juiz não | results/f1.json | [medido] / [não medido] | chave 401 |
```

## Modo enrich

Quando já existe um guia e chegaram novos resultados:

1. **Localize as afirmações** afetadas (número, tabela, ficha, figura).
2. **Compare** o valor antigo com o novo; se a diferença for de método, não de execução,
   registre as duas.
3. **Troque a etiqueta** só quando houver artefato; mantenha `[relatado]` do material
   original quando a fonte não mudou.
4. **Regere figuras** a partir do artefato novo; não edite o PNG à mão.
5. **Rode** `scripts/check_evidence.py` no texto e `scripts/check_guide.py` no PDF.
6. **Registre** um changelog: o que mudou, por que, e o que continua não medido.
7. **Preserve** a versão anterior; não sobrescreva sem deixar rastro.

## Modo review

Quando o usuário pedir revisão, não reescreva o código. Produza um diagnóstico:

1. **Inventário** — o que o código tenta fazer, quais são as versões e qual é a régua.
2. **Lacunas críticas** — sem avaliação, sem baseline, vazamento de gabarito, dado
   tratado como instrução, número sem fonte.
3. **Lacunas altas** — custo não medido, fallback ausente, schema frouxo, filtro
   depois do ranking, métrica única.
4. **Lacunas médias** — nomes, comentários, robustez, repetição, legibilidade.
5. **Plano** — 5–8 ações ordenadas por impacto, cada uma com arquivo:linha e o teste
   que prova a correção.

Use `scripts/check_structure.py` para um primeiro mapa automático. Trate o resultado
como ponto de partida, não como veredito: o script vê sinais, não intenção.

Formato de saída:

| Severidade | Achado | Evidência | Correção | Teste |
| --- | --- | --- | --- | --- |
| crítica | prompt sem conjunto de avaliação | `demo.ipynb`, célula 12 | criar harness antes da v1 | placar v0 vs v1 |

## Modo document

Quando o pedido for um guia/PDF:

1. **Inventarie** os notebooks, células, outputs e decisões. Resultados salvos valem
   mais que prosa; se não houver output, use o que o texto relata e marque `[relatado]`.
2. **Agrupe** por problema, não por arquivo: a ordem do guia é a ordem em que o leitor
   precisa entender, não a ordem das pastas.
3. **Selecione** trechos de código que sustentam a ficha; não despeje o notebook.
4. **Explique** cada decisão com os quatro movimentos e a evidência.
5. **Feche** com catálogo de decisões, glossário, checklist e nota sobre os números.
6. **Valide** que todo número do guia aparece no código, no output ou no texto de
   origem. Se não aparecer, remova ou marque `[não medido]`. Rode
   `scripts/check_evidence.py` no texto e `scripts/check_guide.py` no PDF antes de
   entregar: eles pegam número sem etiqueta, sumário fora da página e página vazia.

Um guia bom não é uma transcrição: é uma **curadoria com rastro**. O leitor deve
conseguir discordar de uma decisão sabendo exatamente qual trecho e qual número a
sustentam.

## Quando não usar

- Scripts descartáveis de uma linha, conversão de arquivo ou CRUD sem modelo.
- Tarefas em que o usuário quer só a resposta, não o artefato explicado.
- Quando não há acesso ao código/dados e o pedido é por um número específico: sem
  fonte, não invente.

## Referências

Leia sob demanda, não tudo de uma vez:

- `references/blueprint.md` — a estrutura canônica, com variantes para demo, desafio e
  produção; templates de células e de `assert`.
- `references/decision-rubric.md` — taxonomia das decisões, exemplos bons e ruins,
  como dosar a quantidade.
- `references/checklists.md` — checklists de intake, avaliação, segurança, custo e
  entrega.
- `references/anti-patterns.md` — os erros que mais se repetem e como diagnosticá-los.
- `references/evidence.md` — hierarquia da evidência, etiquetas, matriz de testabilidade
  e protocolo de execução.
- `references/metrics.md` — árvore de decisão de métrica e o que cada uma não mede.
- `references/publication-qa.md` — sumário, quebras, tabelas, figuras, metadados.
- `references/exemplars.md` — os dois guias prontos como modelo de forma.
- `references/playbooks/` — representação, classificação generativa, agentes em
  produção (function calling, loop/roteador, flag `allowed`, negação/fallback, retries,
  custo/limites, memória 30 dias, lacunas/`source`, HITL), multimodal com evidência
  visual e prompt injection, fine-tuning e compressão.
- `assets/agent_guardrails.py` — esqueleto executável de ferramentas com validação,
  `allowed`, retry, orçamento, fallback e trace.
- `PORTABILITY.md` — como usar em outros hosts e o que é dependência × exemplo.
- `PROMPT.md` — versão compacta para contexto pequeno ou agente sem filesystem.
- `AGENTS.md` — contrato de entrada para agentes que não carregam `SKILL.md`.

## Exemplos de acionamento

- "Crie uma demo de RAG para uma seguradora, no padrão da disciplina." → build.
- "Esse notebook mede o que promete? Revise." → review.
- "Transforme esses notebooks num guia comentado em PDF." → document.
- "Rode os notebooks e acrescente os resultados." → test.
- "Atualize o guia com a nova medição." → enrich.
- "Vale a pena usar few-shot? Mede para mim." → build, etapa de iteração.
- "Meu fine-tuning piorou a extração; o que eu faço?" → review + hipótese de
  regressão comportamental.
