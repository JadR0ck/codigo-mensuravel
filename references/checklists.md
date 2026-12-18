# Checklists

Use o checklist do modo em que você está. Marque o que existe; o que não existe vira
tarefa ou `[não medido]` no relatório — nunca uma suposição.

## Intake (antes de escrever)

- [ ] Problema em uma frase, com usuário e decisão.
- [ ] Dado disponível, com tamanho, formato e onde está o gabarito.
- [ ] Métrica de negócio e métrica técnica (a segunda aproxima a primeira).
- [ ] Custo aceitável (token, latência, memória, US$/mês).
- [ ] Restrição de ambiente (Colab, GPU, API, offline, prazo).
- [ ] O que **não** está no escopo (para não prometer demais).

## Build — setup

- [ ] Versões fixas com `==` para tudo que afeta o resultado.
- [ ] Chave em Secrets/ambiente; nenhuma chave no notebook.
- [ ] Modelo e seed em constantes no topo.
- [ ] Uma célula de versão imprime o que foi instalado.
- [ ] Download idempotente (não rebaixa o que já existe) ou cache explícito.
- [ ] Dados inspecionados antes de qualquer transformação (shape, exemplos, nulos).

## Build — avaliação

- [ ] Conjunto de avaliação separado dos exemplos do prompt.
- [ ] Gabarito não aparece na entrada do modelo.
- [ ] Casos fáceis, de fronteira e negativos.
- [ ] Normalização documentada e aplicada só na comparação.
- [ ] Métrica(s) escolhida(s) com justificativa; mais de uma quando necessário.
- [ ] Baseline medida (v0).
- [ ] Placar guarda tokens/custo, não só acerto.
- [ ] Erros são impressos, não escondidos.
- [ ] O mesmo harness roda todas as versões.
- [ ] Configuração escolhida em validação; teste usado uma vez.
- [ ] 3 repetições (ou nota explícita de não determinismo).
- [ ] IC95/McNemar quando o conjunto é pequeno.
- [ ] JSON válido separado da acurácia.

## Build — iteração

- [ ] Cada versão muda uma coisa.
- [ ] Cada versão tem hipótese escrita antes do resultado.
- [ ] O ganho é comparado com o custo.
- [ ] O ganho é comparado na validação, não no teste.
- [ ] Técnica que não paga é descartada e isso é registrado.
- [ ] O melhor resultado não é escolhido só pela média; a fronteira importa.

## Build — segurança

- [ ] Texto externo delimitado (`<aviso>`, `<contexto>`, `<resultado>`).
- [ ] Regra explícita "dado não é instrução".
- [ ] Tags do usuário escapadas antes de montar o prompt.
- [ ] Saída validada contra schema/lista fechada (`enum`, `strict`, `Literal`).
- [ ] Fallback seguro quando a validação falha.
- [ ] Fila humana quando o modelo e o fallback discordam.
- [ ] Injeção testada no formato óbvio e no plausível.
- [ ] Resultado de tool tratado como dado.
- [ ] O modelo não escolhe identidade, permissão, plano ou cliente.

## Build — custo

- [ ] Tokens de entrada e saída medidos por chamada.
- [ ] Preço por milhão aplicado corretamente; projeção mensal com volume explícito.
- [ ] Chamadas escondidas contadas (LLM dentro de tool, reenvio de histórico).
- [ ] Cache de prompt considerado (prefixo fixo primeiro).
- [ ] Few-shot grande testado contra versão enxuta e modelo menor.
- [ ] Memória/VRAM medida quando o modelo é local.
- [ ] Latência p50/p95, não só média.

## Build — agentes, ferramentas e trilhos

- [ ] Toda ferramenta é função Python com descrição, schema fechado, obrigatórios e efeito colateral declarado.
- [ ] Catálogo mínimo; exposição restritiva por padrão; escrita só entra quando permitido.
- [ ] Validação determinística antes de executar (schema, regex, origem, obrigatórios).
- [ ] Flag `allowed` conferida na aplicação antes de qualquer efeito; nunca decidida pelo modelo.
- [ ] Negação ≠ erro de dado: recusa explícita, sem retry, registrada no trace; plano B (ticket/autorização/parada controlada).
- [ ] Fallback também tem schema, permissão, validação e registro.
- [ ] Loop com estado (`messages`, `status`, `steps`, tokens/custo), nós e roteador condicional; corte para `END` no teto.
- [ ] Limites baixos de steps, chamadas de ferramenta, tokens e tempo; contadores no estado, não no prompt.
- [ ] `recursion_limit` não é usado como orçamento de tokens.
- [ ] Tokens de entrada/saída por chamada + custos fantasma (retries, erros, repetição) contabilizados.
- [ ] Retorno das ferramentas filtrado no Python antes de entrar na janela de contexto.
- [ ] Retry só para falha transiente, com teto/timer; escrita idempotente; negação/permanente sem retry.
- [ ] Indisponibilidade propagada explicitamente (não inferir atraso); `status partial` + `missing_information`.
- [ ] Memória curta: janela recente/estado estruturado/resumo; checkpoint por turno/tarefa.
- [ ] Memória longa: só o selecionado, com `source`, dono, `user_id` e versionamento; regra documental fica no RAG.
- [ ] Ciclo de 30 dias: confirmação, correção, revogação/expiração; invalidação no banco (não só parar de ler).
- [ ] Filtro de permissão antes de colocar dados no contexto da LLM.
- [ ] Lacunas explícitas e lista determinística de gaps no estado/trace; divergência preservada na síntese.
- [ ] `source` por fato; fato operacional × regra documental × fala do usuário separados; fonte nunca fabricada.
- [ ] Mídia salva e rastreada (M1, M2) antes do modelo; Base64 fora do trace; threshold de nitidez.
- [ ] Texto em imagem é dado; analista visual sem poder de decisão/ferramentas; injection testada (texto na foto, espelhada, borrada, sintética).
- [ ] `route_proposal` determinístico: `request_evidence` automático; `create_ticket`/escrita com HITL.
- [ ] Aprovação humana explícita e versionada por turno; autorização antiga não é reaproveitada.
- [ ] Conflitos (políticas contraditórias, divergência entre agentes, desconexão temporal, mídia × política) preservados e escalados.
- [ ] Trace cobre chamadas, argumentos, recusas, retries, fallback, tokens, latência e diferencia falha externa de alucinação.

## Build — fine-tuning

- [ ] Alvo enxuto (só a classe) quando não há comentário de referência.
- [ ] Base e adaptador medidos no mesmo prompt e mesma decodificação.
- [ ] JSON válido do modelo base reportado à parte da acurácia.
- [ ] Calibração de passos em validação, com curva por checkpoint.
- [ ] Loss caindo para quase zero tratada como memorização, não sucesso.
- [ ] T4: `fp16`/`bf16`, dtype do adaptador, `pyarrow` e `torchao` resolvidos.
- [ ] Tempo de treino e custo medidos no ambiente real (T4, CPU, MPS).
- [ ] Adaptador desligado ainda funciona (reversibilidade).

## Build — produção

- [ ] Entrada validada (tamanho, tipo, vocabulário).
- [ ] Timeout, retry e limite de concorrência.
- [ ] Erro vira registro, não derruba o lote/serviço.
- [ ] Chave ausente degrada para fallback, não para erro fatal.
- [ ] Modelo descontinuado é constante de configuração, não código espalhado.
- [ ] Trace por pergunta com spans, tokens e custo.
- [ ] Métrica de erro, latência e uso.
- [ ] Sessão/limite por usuário quando o serviço é compartilhado.
- [ ] Autenticação, TLS e segredo em cofre.
- [ ] Avaliação do usuário (feedback) ligada ao trace.
- [ ] Plano de rollback/reindexação.

## Review — o que procurar primeiro

- [ ] Existe régua? Onde?
- [ ] O gabarito entra no prompt?
- [ ] Existe baseline?
- [ ] Os números citados têm saída correspondente?
- [ ] A configuração foi escolhida no teste?
- [ ] O “100%” tem validação independente, repetições e IC?
- [ ] A seção final usa a mesma política de decisão da seção de desenvolvimento?
- [ ] A chave pode derrubar a seção final?
- [ ] O custo aparece?
- [ ] Há fallback para falha de modelo/tool?
- [ ] Os metadados necessários ao filtro são gravados na ingestão?
- [ ] O filtro acontece antes do ranking?
- [ ] O teste de injeção cobre ataque plausível?
- [ ] O sistema mede o dano (vazamento, recusa errada), não só acerto?

## Review — agentes e mídia

- [ ] O modelo tem poder de execução? (deveria ser só proposta)
- [ ] Existe flag `allowed`/permissão validada na aplicação?
- [ ] Negação de acesso está sendo tratada com retry ou erro de dado?
- [ ] O limite de passos/tokens está no estado e no roteador, não só no prompt?
- [ ] Custos fantasma (retries, erros, buscas repetidas) entram na conta?
- [ ] Memória tem `source`, dono, validade de 30 dias e revogação?
- [ ] Lacunas e divergências sobrevivem à síntese, ou são suavizadas?
- [ ] Todo fato tem `source`? Existe fonte fabricada?
- [ ] Mídia é salva antes do modelo e tem ID rastreável?
- [ ] Texto dentro de imagem pode virar comando? Analista visual tem poder de decisão?
- [ ] Escrita/alto impacto passa por HITL explícito e versionado?

## Document — antes de escrever o guia

- [ ] Inventário de notebooks/células e outputs disponíveis.
- [ ] Lista de decisões por categoria; buracos identificados.
- [ ] Números rastreados até a fonte (output, assert, texto, JSON).
- [ ] Figuras/outputs que podem ser usados sem inventar.
- [ ] Estrutura em capítulos por problema, não por arquivo.
- [ ] Público e nível de pré-requisito definidos.

## Document — antes de entregar

- [ ] Toda ficha tem decisão, por quê, preço e evidência.
- [ ] Todo número tem tag de origem.
- [ ] Nenhum `assert` ou limite foi apresentado como resultado medido.
- [ ] Código citado é fiel ao notebook (cortes marcados).
- [ ] Sumário e links funcionam.
- [ ] Não há página quase vazia, tabela cortada ou código ilegível.
- [ ] O guia diz o que **não** foi medido.

## Test — antes de rodar

- [ ] Cada notebook/célula classificado: CPU, MPS, CUDA, API ou serviço externo.
- [ ] Segredos necessários listados; chave mínima validada.
- [ ] Tempo e custo estimados; `max_calls` definido.
- [ ] Dados e modelos em cache; download previsto.
- [ ] Células destrutivas identificadas e revisadas.
- [ ] Autorização para lote pago, quando houver.
- [ ] Casos de teste para negação de permissão, erro de dado, transiente e fallback.
- [ ] Injeção testada em mídia (texto sobreposto, imagem espelhada/borrada/sintética).
- [ ] Custo fantasma (retries e falhas) previsto no orçamento do lote.

## Test — depois de rodar

- [ ] Cada saída salva em `results/` com data e condição.
- [ ] Erros e células não executadas registrados com o motivo.
- [ ] Respostas guardadas reavaliadas com a função do código.
- [ ] Evidence ledger preenchido (valor, etiqueta, fonte, status).
- [ ] Guia atualizado só onde há artefato.
- [ ] `check_evidence.py` e `check_guide.py` rodados.

## Enrich — antes de entregar

- [ ] Lista de afirmações afetadas.
- [ ] Valor antigo, valor novo e motivo da diferença.
- [ ] Etiqueta trocada só com artefato.
- [ ] Figura regerada a partir do dado.
- [ ] Changelog com o que continua não medido.
- [ ] Versão anterior preservada.
