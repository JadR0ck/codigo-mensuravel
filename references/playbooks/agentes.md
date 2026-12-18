# Playbook — agentes, ferramentas e trilhos

## Quando usar

Tarefas com etapas separáveis, ferramentas externas, escrita em sistemas, memória entre
turnos ou papéis diferentes. Se uma única chamada resolve, um agente é custo sem ganho.
Leia junto com `multimodal.md` quando a entrada incluir imagem, vídeo ou áudio.

## Decisões típicas

1. **O modelo propõe; a aplicação autoriza e executa.** Toda ferramenta é uma função
   Python com validação determinística antes e depois. O modelo nunca executa código.
2. **Expor de menos antes de expor de mais.** Comece com ferramentas de leitura e só
   acrescente escrita/criação ao catálogo quando a política permitir; se expuser, mantenha
   um `if` de permissão na execução (defesa em profundidade).
3. **Permissão não é opinião do modelo.** Flag `allowed`/`allow`, escopo por agente e
   etapa (`actor`, `task_id`) vivem no estado e no código, não no prompt.
4. **Negação não é erro de dado.** Falta de permissão não se resolve com retry nem com
   mais tokens: devolva recusa explícita, registre no trace e ofereça plano B.
5. **Limite baixo primeiro.** Steps, chamadas de ferramenta, tokens e tempo têm teto no
   estado; ao atingir, o roteador corta para `END` sem pedir "mais uma tentativa".
6. **Custo fantasma entra na conta.** Retries, erros de formato, buscas repetidas e
   resultados inconclusivos contam tokens, latência e dólares.
7. **Memória é seleção, não despejo.** Curta na janela/estado; longa só com fato
   relevante, `source`, dono e validade (padrão 30 dias). Regra documental fica no RAG.
8. **Lacuna é dado de primeira classe.** "Não sei", `partial` e `missing_information`
   viajam no estado e no trace; a síntese não suaviza divergência nem inventa ausência.
9. **Fonte por fato, nunca fabricada.** Se um dado chega sem `source`, desconfie; separe
   fato operacional, regra documental e fala do usuário.
10. **Escrita e alto impacto passam por humano.** Aprovação é explícita, versionada por
    turno e nunca reaproveitada para outra condição. Sandbox antes da produção.

---

## 1. Function calling: ferramenta é função Python com contrato

Por baixo dos panos, toda ferramenta é uma função/script Python que consulta um
dicionário/JSON, acessa um banco ou chama uma API. O modelo só devolve a **intenção**
(nome, argumentos, ID); a execução e as travas ficam na aplicação.

- **Manual:** criar a função, descrever a ferramenta, declarar o schema dos argumentos e
  registrá-la no loop — quatro partes que precisam ficar coerentes.
- **Com framework (ex.: LangChain):** o decorador `@tool` gera o contrato que o modelo
  enxerga; ainda assim, a validação de negócio continua sendo sua.
- **Validação determinística antes de rodar:** `if`s, schema e regex dentro ou antes da
  execução real. Formato inválido (ex.: ID de cliente fora do padrão) nem dispara a
  função: devolve erro cedo, economizando tempo e tokens.
- **Protocolo do provedor muda, a execução não.** Na OpenAI o diálogo usa
  `function_call` / `function_call_output`; na Anthropic, `tool_use` / `tool_result`.
  Trocar de provedor exige adaptar o mapeamento, mas quem executa continua sendo a sua
  aplicação.
- **Correlação de chamadas (LangChain/LangGraph):**
  - `AIMessage.tool_calls` traz nome, argumentos e um ID único quando o modelo decide
    chamar uma ferramenta;
  - antes de executar, a aplicação valida schema, origem dos dados e permissão naquela
    etapa;
  - `ToolMessage.tool_call_id` devolve o resultado com o mesmo ID, correlacionando
    exatamente cada resposta à sua solicitação — inclusive em chamadas paralelas ou da
    mesma ferramenta com argumentos diferentes.
- **Muitas APIs que mudam o tempo todo:** manter todas hardcoded no agente gera trabalho
  duplo. Exponha as ferramentas via **MCP** (catálogo) e centralize a manutenção no
  servidor.

### Contrato mínimo de uma ferramenta

| Campo | Por quê |
| --- | --- |
| nome e descrição curtos | o modelo escolhe pelo texto; descrição vaga gera chamada errada |
| schema dos argumentos (tipos, obrigatórios, enum) | barra chamada incompleta antes da execução |
| efeito colateral (`read` / `write` / `money`) | define se precisa de permissão e HITL |
| flag `allowed` (por ferramenta/etapa/actor) | autorização pertence à aplicação |
| validação de entrada e de saída | dados inventados pelo modelo não entram no sistema |
| política de erro e fallback | diz o que fazer em erro de dado, negação e transiente |
| trace (quem, quando, quê, custo) | permite separar falha externa de alucinação |

---

## 2. Loop com estado, nós e roteador (LangGraph ou equivalente)

Para sair de uma execução linear e controlar ciclos, revisões e limites, modele o fluxo
como grafo de estado — não como "deixe o modelo decidir".

- **Estado (`State`):** objeto que trafega entre os nós com:
  - `messages` (histórico com reducer);
  - `status` (`running`, `done`, `interrupted`, `denied`);
  - contadores operacionais: `steps`, `tool_calls`, `tokens_in`, `tokens_out`, `cost`,
    `started_at`, `retries`, `attempts_by_tool`;
  - campos de negócio: `task_id`, `actor`, `allowed`, `source`, `gaps`, `missing_information`.
  - Campos operacionais **não** vão para o prompt da LLM.
- **Nós:** funções Python comuns que encapsulam cada etapa — nó do modelo, nó das
  ferramentas, nó de finalizar (e, se houver, nó de reconciliação/revisão).
- **Aresta condicional (roteador):** função Python `if/else` executada logo após o nó do
  modelo. Ela inspeciona `messages[-1]` e o estado:
  - se `tool_calls` existe **e** `status` ativo **e** `steps`/`tool_calls` dentro do teto
    → nó de ferramentas (executa Python e volta ao modelo);
  - caso contrário (sem `tool_calls` ou limite atingido) → nó de finalizar → `END`.
- **Corte imediato ao atingir o limite:** o roteador não devolve a mensagem ao modelo para
  "pedir mais uma tentativa" nem para "embelezar" o texto; devolve o estado atual ou a
  mensagem padrão da função de saída.

```text
[model] ──tool_calls e orçamento ok──▶ [tools] ──▶ [model]
   │
   └──sem tool_calls ou teto atingido──▶ [finalize] ──▶ END
```

**Perigo de autonomia cega:** confiar que o modelo vai se comportar é falha de
arquitetura. Coloque trilhos: estado explícito, rotas determinísticas, limites de passos,
permissões na aplicação com fallback, sandbox para ação crítica e tracing para auditar.

---

## 3. Permissões: flag `allowed` e validação pré-execução

Quatro camadas determinísticas entre o pedido do modelo e o efeito real:

1. **Exposição controlada (primeira barreira):**
   - *restritiva por padrão:* só ferramentas de consulta entram no catálogo; criar
     chamado/escrita só é adicionado quando o código confirma a permissão;
   - *permissiva por padrão:* a ferramenta aparece, mas um `if` determinístico barra a
     execução quando a condição não é atendida.
2. **Validador pré-execução (onde entra `allowed`):**
   - nome está na lista permitida e todos os argumentos obrigatórios vieram;
   - integridade: não nulo, formato/schema (regex, prefixo, enum) e origem válida — não
     foi inventado pelo modelo;
   - permissão: flag `allowed` ativa para aquela ferramenta **naquela etapa/actor**;
   - se a flag estiver ausente/falsa: interrompe antes de qualquer efeito, retorna
     `ação sem autorização` e grava a recusa no trace.
3. **Validação de saída e efeitos:** resultado da ferramenta é dado, não instrução; antes
   de escrever, confira schema, idempotência e escopo.
4. **Contrato por agente/etapa (multi-agentes):** cada agente declara ferramentas,
   limites e retornos; `task_id` e `actor` no estado/trace garantem que o nó só aciona o
   que lhe é autorizado naquele passo. Filtre permissão **antes** de colocar dados no
   contexto da LLM: se entrou no contexto, o modelo pode usar mesmo se instruído a ignorar.

### Erro de dado × negação de acesso

| Tipo | Exemplo | Retry? | O que fazer |
| --- | --- | --- | --- |
| **Dado/argumento** | `order_id` com formato errado, campo obrigatório ausente | sim, após corrigir | pedir ao usuário ou tentar corrigir o argumento |
| **Negação de permissão** | sem flag `allowed`; banco barrou o usuário | **não** | recusa explícita, registrar trace, plano B (ticket/autorização) ou parada controlada |
| **Falha transiente** | timeout, 429, `service_unavailable` | sim, com teto e timer | retry limitado no estado; depois degradar com transparência |
| **Falha permanente** | 404 de recurso inexistente, contrato quebrado | **não** | informar e mudar de rota |
| **Ausência de dado válido** | consulta ok, campo vazio | não repetir igual | marcar `partial`/`missing_information` e dizer "não há esse dado" |

---

## 4. Negação de acesso, plano B e falhas transientes

**Negação não é erro de código nem de raciocínio do modelo.** O agente pode ter escolhido
a ferramenta certa com os argumentos certos e o banco/sistema barrou por falta de acesso.
Nenhum token extra resolve; repetir só queima orçamento.

- **Recusa explícita, nunca silenciosa:** não devolva vazio nem omita a falha (erro
  silencioso vira alucinação). Retorne mensagem clara: `ação sem autorização` ou
  `serviço indisponível`.
- **Plano B (fallback) direcionado:** ao receber o bloqueio, ofereça alternativa segura —
  abrir chamado técnico registrando que falta a flag de permissão, solicitar autorização,
  ou encerrar o fluxo de forma controlada no roteador. O próprio fallback também tem
  validação de requisitos e permissão.
- **Não misture erro de argumento com negação:** chame o usuário para corrigir dado; para
  permissão, mude de rota — tentar de novo é inútil.
- **Composição da resposta:** antes de exibir, a aplicação garante que o texto explica o
  limite encontrado de forma útil e dentro das regras do negócio.

### Retries só para falhas transientes

- Defina **limites e timers** por agente/ferramenta (ex.: até 2–3 tentativas, espera de
  segundos a minutos crescente). Sem teto, erro permanente vira loop infinito.
- **Contador de tentativas no estado**, não no prompt ("você está na 2ª tentativa" não
  deve ser instrução para a LLM).
- **RAG agêntico:** teto rígido de reformulações de busca (ex.: no máximo 2); ao acabar,
  o agente responde "não sei"/"não consegui" em vez de alucinar.
- **Contabilize o retrabalho:** cada retry soma latência e custo — inclusive as
  tentativas que falharam, em especial as que deram errado.
- **Indisponibilidade não prova atraso:** se a ferramenta deu timeout/erro, passe o erro
  explícito ao sintetizador. Nunca assuma "se não respondeu, é porque o pedido atrasou".
  Diferencie "sem previsão de entrega" de "serviço caiu".
- **Idempotência e retomada:** repetir escrita não pode duplicar efeito; em sistemas
  distribuídos/MCP use mensageria e checagem de consistência até o retorno. Se o agente
  cair e voltar, recarregue a memória e compare o horário da última informação recebida
  com a última processada antes de continuar.

---

## 5. Custo, orçamento e passos máximos

### Tokens e custo real

- Registre **tokens de entrada e saída por chamada** (incluindo tokens de raciocínio em
  modelos que cobram pensamento) e o custo estimado com preço explícito.
- **Custos fantasma:** conte tentativas erradas, erros de formato, resultados
  inconclusivos e chamadas repetidas. O caminho infeliz também consome orçamento.
- **Metadados de orçamento no estado:** tokens consumidos, tempo decorrido, limite de
  tamanho da resposta — invisíveis à LLM, visíveis ao roteador e ao trace.
- **Higiene de contexto:** filtre o retorno das ferramentas no Python e envie à LLM só o
  estritamente necessário; despejar JSON bruto encarece, degrada o foco e aumenta a
  superfície de injeção.
- **`recursion_limit` não é orçamento de tokens.** Ele limita a profundidade do grafo; o
  teto de tokens/custo precisa de contadores explícitos no estado.

### Limites de passos e chamadas

- **Comece baixo:** por exemplo, 6 steps, 8 chamadas de ferramenta e teto de tokens — ou
  no máximo 2 buscas no RAG. Amplie só com evidência de que o teto está cortando o
  caminho feliz.
- O roteador combina `tool_calls` **e** orçamento (`steps`/chamadas/status); ao estourar,
  vai direto para `END` e devolve estado/mensagem padrão.
- **Regra de ouro do troubleshooting:** não aumente todos os limites ao primeiro corte.
  Inspecione o trace: a rota está bem definida? descrição/schema da ferramenta estão
  claros? o agente repete a mesma busca com query idêntica? as condições de saída do
  roteador estão corretas?

---

## 6. Memória: curta, longa e ciclo de vida de 30 dias

Quatro eixos: **duração** (turno, conversa, múltiplas conversas), **visibilidade**
(privada, compartilhada), **representação** (mensagens, campos estruturados, resumo,
episódios) e **armazenamento** (RAM, arquivo, banco). Ter algo na memória **não** concede
permissão para agir.

### Memória curta (sessão/thread)

- Não é automática: chamadas puras à API esquecem o turno anterior; grave o histórico, o
  estado estruturado ou ambos.
- A fronteira curta × longa é **onde a informação vive**, não um relógio.
- Controle a janela de contexto:
  - *janela recente* (`RECENT_TURNS`): simples, mas perde o começo do caso;
  - *estado estruturado*: `order_id`, restrições do usuário, contadores — determinístico;
  - *resumo por LLM*: comprime, mas pode apagar detalhe sensível (ex.: uma negação).
- **Checkpoints por turno** salvam o estado ao concluir cada etapa/turno.

### Memória longa e compartilhada

- Guarde **só o selecionado**: fatos relevantes, referências de caso, preferências do
  usuário (ex.: estilo curto/detalhado). Regra documental do negócio pertence ao RAG,
  não à memória.
- **Recarregar sem regerar:** ao retomar conversa antiga, leia da memória persistente em
  vez de reenviar todo o histórico para a LLM reprocessar — economiza e evita respostas
  divergentes.
- **Compartilhada (multi-agentes):** isolamento por `user_id`, dono claro de cada campo
  (quem lê/escreve), tratamento de conflito de versão (ex.: `board_conflict`,
  `field_not_owned`) e filtro de permissão **antes** da chamada à LLM.

### Ciclo de vida de 30 dias

1. **Confirmar:** ao gravar preferência/dado persistente, registre formato, fonte
   (metadados de origem) e prazo padrão de **30 dias**. Ao vencer, peça confirmação
   explícita; sem confirmação, revogue.
2. **Corrigir (versionar):** nova informação invalida/substitui a anterior (linha nova ou
   flag de inativação), sem sobrescrever histórico.
3. **Revogar/expirar:** dado vencido ou revogado sai de qualquer seleção futura.
4. **Esquecer no store não apaga o passado:** traces, backups e logs antigos permanecem —
   diga isso na política. E "parar de ler" um campo sem invalidar no banco deixa outro
   agente/sistema consumir o dado vencido.

---

## 7. Consistência, lacunas e `source`

Regra transversal a RAG, memória, MCP e revisão humana: **não omitir, inventar,
transformar ou manipular informação**; preserve fatos, fontes e lacunas.

- **Informar quando não há dado:** "não sei" é resposta válida. Se a consulta retornou
  `service_unavailable`, mantenha `status: partial` e registre em `missing_information`;
  não deduza atraso pela ausência de resposta.
- **Ausência antes = ausência depois (RAG):** exemplo genérico em documento não preenche
  dado operacional que falta; a resposta correta pode ser reconhecer a lacuna.
- **Preservar divergências:** em *fan-out and synthesize*, o sintetizador coleta
  evidências e lacunas sem criar fato novo; conclusões conflitantes permanecem visíveis.
- **Lista determinística de gaps:** em vez de pedir à LLM "faltou algo?", construa em
  Python a lista do que se sabe e do que não se sabe, guarde no estado/trace (fora do
  alcance do modelo) e barra se a resposta inventar um dado marcado como lacuna.
- **`source` por fato:** contrato de entrada/saída de agentes exige `task_id`, `actor` e
  `source` de cada fato verificado. Informação sem `source` é suspeita; fonte nunca é
  fabricada.
- **Separe três origens:** fato operacional (banco/ferramenta), regra documental (RAG com
  citação) e fala do usuário (pode estar errada; confirme). Não misture tudo.
- **Verifique a fonte:** metadados de quem alterou/quando, checagem de consistência e
  rotina de teste; base sem verificação é alarme de incêndio nunca testado.
- **Retomada após queda:** recarregue memória e cheque lacunas de tempo entre o último
  dado recebido e o último processado antes de continuar.

---

## 8. Mídia, prompt injection e revisão

Quando a entrada inclui foto, vídeo ou áudio, leia `references/playbooks/multimodal.md`.
Resumo operacional:

- salve a mídia **antes** de enviar ao modelo, com ID de evidência (M1, M2) e metadados;
  não coloque Base64 no trace;
- separe **fato observável** (risco, deformação, objeto visível) de **lacuna** (interior da
  caixa, causa, vínculo caixa–produto);
- texto dentro da imagem é **dado**, nunca autorização; analista visual só descreve, não
  decide nem executa ferramenta;
- nitidez mínima definida por threshold; imagem borrada não permite afirmação;
- roteamento determinístico (`route_proposal`) para `request_evidence`, `create_ticket`
  sempre com HITL e critério de parada para não pedir evidência em loop.

---

## 9. Human-in-the-loop e resolução de conflitos

- **Quando acionar:** ação de alto impacto/risco financeiro (reembolso, devolução,
  coleta), escrita sensível (`create_ticket`), escape de sandbox, documentação omissa.
- **Autoconfiança não autoriza:** mesmo com "alta confiança" do modelo (modelos treinados
  com RL tendem a superestimar certeza), escrita passa por revisão humana.
- **Filtro automático antes do humano:** falta de observação/prova ou conflito evidente
  roteia deterministicamente para `request_evidence` sem ocupar o operador.
- **Tela de revisão:** proposta resumida, observações, mídias rastreadas (M1, M2, vídeos,
  áudios), políticas recuperadas pelo RAG e, principalmente, **as lacunas**.
- **Aprovação explícita e versionada:** aprovar/rejeitar/salvar/pedir nova evidência; cada
  novo turno gera nova proposta versionada — nunca reutilize autorização antiga para
  condição diferente. Grave decisão, identidade, versão e timestamp no trace.
- **Conflitos:**
  - *políticas/documentos contraditórios vigentes:* decisão de negócio; reconheça o
    conflito, preserve fontes e escale para humano em vez de inventar;
  - *divergência entre especialistas (fan-out):* mantenha a divergência na síntese e use
    lista determinística de fatos + gaps;
  - *desconexão temporal:* agente conciliador/reconciler detecta diferença entre ramos e
    reprocessa ou escala para humano;
  - *conflito mídia × política (injection):* separa analista visual do analista seguinte,
    confronta a frase da imagem com a regra oficial e pede nova evidência ou escala.

---

## Template executável

`assets/agent_guardrails.py` traz um esqueleto em Python puro com: catálogo de
ferramentas, flag `allowed`, validação pré-execução, distinção dado × permissão ×
transiente, retry com teto, orçamento de tokens, fallback, trace e estado de saída.
Adapte os nomes e o domínio; mantenha as travas.

## Métricas

| Pergunta | Métrica |
| --- | --- |
| o agente terminou? | status final, taxa de `END` por orçamento/erro |
| respeitou permissão? | chamadas negadas / tentativas sem `allowed`; 0 efeitos após negar |
| errou por quê? | erro de dado × negação × transiente × permanente |
| quantos passos/chamadas? | steps e tool calls por execução; % que bateu no teto |
| quanto custou de verdade? | tokens in/out, custo total e **custo fantasma** (retries, erros, repetição) |
| quanto demorou? | latência p50/p95 por etapa e total |
| a ferramenta acertou? | argumentos válidos na 1ª tentativa; taxa de retry por ferramenta |
| quantas lacunas? | gaps declarados vs preenchidos; alucinações detectadas em campo marcado como lacuna |
| memória está válida? | registros expirados/revogados filtrados; % de confirmações em 30 dias |
| mídia é defensável? | evidências salvas/rastreadas; injection bloqueada; % de imagens abaixo do threshold |
| quanto o humano pesa? | fila de revisão, tempo até decisão, taxa de aprovação/rejeição |

## Armadilhas

- **Agente demais.** Três agentes para uma tarefa de uma chamada triplicam o custo.
- **Permissão no prompt.** "Você tem permissão para criar ticket" não é controle de
  acesso; quem valida é o código.
- **Retry em negação.** Insistir em erro de permissão ou 404 só queima orçamento.
- **Fallback sem trava.** O plano B também precisa de schema, permissão e registro.
- **Erro silencioso.** Retornar vazio para negado/indisponível faz o modelo inventar.
- **Limite só no prompt / `recursion_limit` como orçamento.** Contadores vivem no estado e
  o roteador corta.
- **Memória eterna.** Preferência sem validade, sem fonte, sem revogação ou sem dono vira
  dado obsoleto servido com confiança.
- **Permissão depois do contexto.** Filtrar depois que o dado entrou na janela da LLM não
  protege nada.
- **Resumo que apaga divergência.** Síntese que "harmoniza" conflitos esconde lacuna.
- **Fonte fabricada ou fato sem `source`.** Sem rastreabilidade não há auditoria.
- **Texto da imagem tratado como comando.** Prompt injection em mídia é vetor real;
  analista visual não tem poder de decisão.
- **Aprovação antiga reaproveitada.** Nova evidência ou novo turno = nova proposta.
- **Trace duplicado ou ausente.** Duas bibliotecas contam custo duas vezes; zero trace
  não permite saber se a falha foi externa ou alucinação.
- **Misturar sessões/pedidos.** `session_id`/`task_id` errado torna o trace ilegível.

## Critério de saída

- [ ] Toda ferramenta tem descrição, schema fechado, efeito colateral e validação.
- [ ] Catálogo mínimo; escrita só quando permitido (exposição controlada).
- [ ] Flag `allowed` verificada na aplicação antes de qualquer efeito colateral.
- [ ] Negação ≠ erro de dado; recusa explícita, sem retry, com plano B/parada controlada.
- [ ] Retry só para transiente, com teto/timer no estado; contadores fora do prompt.
- [ ] `steps`, chamadas, tokens, custo e tempo limitados; roteador corta para `END`.
- [ ] Custo fantasma (retries, erros, repetição) contabilizado; tool outputs filtrados.
- [ ] Memória curta/longa com seleção, `source`, dono e validade de 30 dias com revogação.
- [ ] Gaps explícitos (`partial`, `missing_information`, "não sei") e divergências
      preservadas; lista determinística de gaps no estado/trace.
- [ ] `source` por fato; fato operacional, regra documental e fala do usuário separados.
- [ ] Mídia salva/rastreada antes do modelo; texto em mídia é dado; analista visual sem
      poder de decisão.
- [ ] Escrita/alto impacto com HITL explícito, versionado e auditado; conflitos escalados.
- [ ] Trace cobre tentativas, argumentos, recusas, fallback, tokens, latência e resultado
      — e permite separar falha externa de alucinação.
