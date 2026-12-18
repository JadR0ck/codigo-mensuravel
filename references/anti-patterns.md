# Anti-padrões

Os erros abaixo aparecem em quase toda demo de IA. Eles não são pecados morais; são
atalhos que custam caro depois. O trabalho da skill é detectá-los cedo e oferecer o
conserto mais barato.

## 1. Prompt sem régua

**Sintoma** — o notebook tem cinco versões de prompt, mas nenhuma função que compara
com um gabarito. A conclusão é "ficou melhor".

**Por que dói** — sem régua, não se sabe se o ganho veio do prompt, do modelo, da
temperatura ou do acaso; e não se detecta a regressão.

**Conserto** — antes da próxima versão, criar `avalia()` + conjunto com `gold` + placar
de acertos e tokens. Medir a versão atual como baseline.

## 2. O gabarito dentro do prompt

**Sintoma** — o campo `gold`, `valor_esperado` ou `reference` é passado inteiro para o
modelo.

**Por que dói** — o acerto mede cópia, não generalização; em produção, o campo não
existe e o sistema falha.

**Conserto** — montar a entrada só com o texto do caso; manter o gabarito na função de
avaliação.

## 3. Few-shot no conjunto de teste

**Sintoma** — os exemplos do prompt são os mesmos casos do placar.

**Por que dói** — memorização apresentada como capacidade. O número fica alto e não se
transfere.

**Conserto** — separar arquivos/conjuntos; exemplos novos, de preferência de fronteira.

## 4. Métrica única

**Sintoma** — "acurácia 87%" sem recorte por tipo, sem custo, sem erro.

**Por que dói** — a média esconde o caso que o negócio mais precisa (fronteira,
vazamento, recusa errada). Um modelo pode subir a média e piorar o risco.

**Conserto** — pelo menos duas lentes: acerto total + recorte crítico; qualidade +
custo; busca + geração.

## 5. Modelo maior como primeira resposta

**Sintoma** — o problema não funciona, e a solução proposta é trocar para o modelo de
ponta.

**Por que dói** — encarece sem diagnosticar; muitas vezes o problema é contrato,
contexto ou dado, não capacidade.

**Conserto** — medir o modelo atual com um prompt estruturado e uma baseline; só então
comparar modelos, com custo.

## 6. Custo depois

**Sintoma** — a qualidade é medida, o custo é "visto na fatura".

**Por que dói** — a versão mais cara pode ser a escolhida; não há como projetar o
mensal nem comparar arquiteturas.

**Conserto** — tokens/custo no mesmo placar da qualidade; projeção com volume
explícito.

## 7. Demo sem produção

**Sintoma** — "funciona no notebook" e o link é compartilhado sem limite, autenticação,
trace ou fallback.

**Por que dói** — o custo explode, o erro é invisível e uma pergunta ruim derruba o
serviço.

**Conserto** — antes de publicar: limite por sessão/usuário, fallback, trace, métrica
de erro, segredo no servidor.

## 8. Dado tratado como instrução

**Sintoma** — o texto do usuário entra no prompt sem delimitação; o resultado da tool
entra como mensagem comum.

**Por que dói** — injeção de prompt, vazamento de instruções e decisões desviadas.

**Conserto** — tags, regra "dado não é instrução", escape de `<`/`>` e validação da
saída. Nenhuma camada sozinha resolve.

## 9. Filtro depois do ranking

**Sintoma** — busca os K melhores do acervo inteiro e só então descarta os de outro
plano/cliente.

**Por que dói** — os K podem ser todos do grupo errado; sobram poucos ou nenhum
candidato válido.

**Conserto** — pré-filtro no índice (`where`/`filter`), com vocabulário exato e
validação do valor.

## 10. Metadado que não existe

**Sintoma** — a busca quer filtrar por `plano`, mas o campo não foi gravado na
ingestão.

**Por que dói** — o filtro não tem o que usar; a correção exige reindexar.

**Conserto** — definir os metadados antes de indexar: identidade, fonte, versão,
página, grupo. O que não é gravado não pode ser filtrado.

## 11. Chunk por tamanho fixo em documento estruturado

**Sintoma** — corte a cada 500/1000 caracteres, ignorando títulos, cláusulas e seções.

**Por que dói** — mistura assuntos no mesmo vetor, corta cláusulas e piora a citação.

**Conserto** — cortar pela estrutura (título, cláusula, seção); manter tabelas inteiras;
usar sobreposição só quando não há estrutura.

## 12. Agente sem limite

**Sintoma** — "deixe o modelo decidir quantas ferramentas chamar" sem teto de rodadas,
custo ou tempo.

**Por que dói** — loop, custo imprevisível, latência e respostas que nunca fecham.

**Conserto** — passada fixa (pedir → executar → responder), `tool_choice` na segunda
chamada, limite de tokens/tempo e fallback.

## 13. Fine-tuning como primeira opção

**Sintoma** — o modelo não segue o formato, e a proposta é fine-tunar.

**Por que dói** — fine-tuning não conserta prompt ruim, dado ausente ou schema frouxo;
custa GPU, tempo e avalição.

**Conserto** — prompt + schema + few-shot primeiro; fine-tuning quando há dados
rotulados, ganho medido e necessidade de estilo/comportamento.

## 14. Fine-tuning sem regressão

**Sintoma** — mede o alvo (tom, extração) e não mede o que não podia piorar.

**Por que dói** — o modelo melhora o alvo e esquece fatos, formato ou segurança.

**Conserto** — bateria de regressão com casos de segurança, formato e fatos; comparar
antes/depois; testar reversibilidade do adaptador.

## 15. Quantização/poda sem qualidade

**Sintoma** — compara memória e tokens/s, mas não os campos corretos ou a perplexidade.

**Por que dói** — a versão "eficiente" pode perder 6 pontos de qualidade e ninguém vê.

**Conserto** — medir memória, velocidade **e** qualidade na mesma bancada; usar um
critério de aceite antes de ver a tabela.

## 16. Número sem fonte

**Sintoma** — "reduz 40% do custo", "acerta 92%", sem saída, tabela ou cálculo.

**Por que dói** — o guia perde credibilidade e o leitor não consegue discordar.

**Conserto** — rastrear até output/assert/texto/JSON; se não houver, `[não medido]` ou
remover. Nunca preencher com estimativa apresentada como medição.

## 17. Perplexidade como decisão de compressão

**Sintoma** — a versão podada sobe 4% de PPL e é aprovada; os campos corretos caem 53
pontos.

**Por quê** — a PPL mede a referência token a token, com o texto correto fornecido. Não vê
a propagação do erro na geração livre nem o JSON inválido.

**Conserto** — PPL como alarme; tarefa aceita, campos e JSON válido como decisão.

## 18. F1/ROUGE como prova de verdade

**Sintoma** — a resposta que copia a referência e troca dois fatos lidera as métricas.

**Por quê** — sobreposição de palavras não detecta negação nem fato trocado.

**Conserto** — usar F1/ROUGE como diagnóstico e um juiz com critério de fidelidade +
amostra humana para a decisão.

## 19. CLIP score como qualidade de imagem

**Sintoma** — uma imagem borrada ou anatomicamente errada recebe CLIP alto e é aprovada.

**Por quê** — o CLIP mede aderência ao prompt, não nitidez/estética.

**Conserto** — CLIP + tempo + revisão humana; para catálogo, critério visual próprio.

## 20. Critério que omite vazão

**Sintoma** — o critério tem qualidade e memória; a versão escolhida é 3,5× mais lenta.

**Por quê** — o eixo que importa para o usuário ficou fora do critério.

**Conserto** — escrever o critério com todos os eixos: qualidade, memória, latência,
custo e operação.

## 21. Resumo de bancada como verdade

**Sintoma** — usar o campo `resumo` pré-calculado sem reavaliar as respostas guardadas; a
regra de normalização mudou e os números não batem.

**Por quê** — o resumo é uma foto com a régua da época.

**Conserto** — reavaliar com a função atual; registrar a diferença.

## 22. Rodar lote pago sem checar a chave

**Sintoma** — 401 no meio de 30 chamadas; metade do notebook não executa.

**Por quê** — a chave não foi validada antes.

**Conserto** — uma chamada mínima (`max_tokens=1`), orçamento e parada imediata em 401/403.

## 23. Escolher a configuração no teste

**Sintoma** — roda E1..E6 no `df_test`, escolhe a melhor e reporta esse número como
resultado.

**Por que dói** — o teste vira treino por seleção; com 60 casos, cada acerto vale 1,7 p.p.
e a melhor de seis configurações quase sempre parece melhor do que é.

**Conserto** — separar validação (20% do treino ou um holdout) e escolher nela; o teste
roda uma vez, para confirmar. Se escolher no teste, diga e reporte a validação como
estimativa conservadora.

## 24. “100% no teste” como manchete

**Sintoma** — a seção final imprime 100% em 60 chamados e o texto trata como acurácia de
produção.

**Por que dói** — 60/60 é compatível com 95% de acurácia real; sem intervalo e sem
validação independente, é anedota. A API também varia entre rodadas.

**Conserto** — reportar IC95, 3 repetições e a validação independente; usar o número
conservador como manchete.

## 25. `temperature=0` como determinismo

**Sintoma** — “com temperatura 0 o resultado é sempre igual” e uma única rodada vira
veredito.

**Por que dói** — a API não garante determinismo; uma diferença de 1 chamado muda a
conclusão quando n é pequeno.

**Conserto** — repetir 3× e reportar média/min/max; se possível, fixar `seed` no provedor
e testar.

## 26. JSON livre + regex em vez de schema fechado

**Sintoma** — o prompt pede “responda em JSON” e o código tenta `json.loads` com `try`,
regex e fallback de campo.

**Por que dói** — classe inventada, campo faltando e aspas quebradas viram erro de
avaliação; o parser esconde a falha de contrato.

**Conserto** — JSON Schema com `enum` e `strict` (Structured Outputs) + validação local;
o parser continua como rede, não como contrato.

## 27. Fine-tuning calibrado no teste

**Sintoma** — o callback avalia a acurácia no `df_test` a cada 30 passos e o melhor passo
é escolhido ali.

**Por que dói** — o adaptador é selecionado no teste; o número final mede seleção, não
generalização.

**Conserto** — avaliar em validação; o teste só confirma o checkpoint escolhido. Se o
template exigir testar durante o treino, registre a ressalva e mantenha uma validação
limpa.

## 28. Comentário fixo por classe como explicação

**Sintoma** — o alvo de treino é `{"classe": ..., "comentario": frase_da_classe}` e o
texto vende o comentário como explicação do caso.

**Por que dói** — o modelo aprende a repetir a frase; o comentário não diz nada sobre
aquele chamado e não ajuda o atendente.

**Conserto** — se não há comentário de referência, treine só a classe; se precisa de
explicação, gere-a com um modelo maior ou colete referência humana e meça fidelidade.

## 29. `assert` da chave na seção final

**Sintoma** — a célula final faz `assert chave` e, sem a chave, o notebook para antes de
qualquer resultado.

**Por que dói** — o ambiente de correção pode não ter a chave; “erro na execução” vira
desconto, mesmo que o resto esteja certo.

**Conserto** — chave ausente vira aviso + fallback determinístico (regra/TF-IDF) + modo
`[não medido]`; a seção final nunca morre por segredo.

## 30. Few-shot gigante sem medir custo

**Sintoma** — 14 exemplos de fronteira, 2.600 tokens por chamado, e a decisão ignora o
preço.

**Por que dói** — o ganho de 3 p.p. pode custar 4× mais por chamado; em volume, o
trade-off se inverte.

**Conserto** — tokens/chamado na mesma tabela da acurácia; testar cache de prompt,
redução de exemplos e modelo menor.

## 31. Desenvolvimento e seção final com políticas diferentes

**Sintoma** — o texto diz “o TF-IDF decide, o SLM só comenta”, mas a função de produção
faz `classe_final = classe_slm if ok else classe_tfidf`.

**Por que dói** — o leitor avalia uma política e o código executa outra; a acurácia, a
fila humana e o teste de injeção medem a política errada.

**Conserto** — uma única função de decisão, importada pelas duas seções; um teste que
verifica quem decide quando os dois discordam.

## 32. Baseline de formato confundido com baseline de classificação

**Sintoma** — o modelo base, com o prompt de fine-tuning, devolve texto livre e marca 0%;
o texto conclui que “o ajuste triplicou a acurácia”.

**Por que dói** — o 0% mede contrato (JSON), não capacidade de classificar; o ganho do
adaptador fica inflado.

**Conserto** — reportar JSON válido separado; comparar o base com um prompt que peça o
mesmo formato ou usar o zero-shot como baseline de classe.

## 33. Autonomia sem trilhos

**Sintoma** — “deixe o modelo decidir quando parar”; não existe estado, roteador
determinístico nem teto de passos; o prompt só pede “seja objetivo”.

**Por que dói** — loop, custo imprevisível e ação não autorizada. Confiar na autonomia
do modelo é falha de arquitetura, não escolha de estilo.

**Conserto** — grafo de estado (`messages`, `status`, `steps`, tokens), roteador `if/else`
que checa `tool_calls` e orçamento, corte imediato para `END` no teto, sandbox para ação
crítica e tracing.

## 34. Permissão da LLM em vez da aplicação

**Sintoma** — o prompt diz “você tem permissão para abrir chamado”; o código não checa
`allowed`; a ferramenta de escrita fica no catálogo o tempo todo.

**Por que dói** — o modelo pode chamar a ferramenta mesmo sem autorização; prompt não é
controle de acesso.

**Conserto** — flag `allowed`/`allow` na aplicação, exposição restritiva por padrão
(ferramenta de escrita só entra quando permitida) e validação pré-execução que barra
antes de qualquer efeito.

## 35. Retry em negação de acesso ou erro permanente

**Sintoma** — o agente repete a ferramenta depois de 403/negação ou 404, “tentando mais
uma vez” e queimando orçamento.

**Por que dói** — negação e falha permanente não se resolvem com tentativas; tokens e
latência são gastos sem chance de sucesso.

**Conserto** — classificar o erro (dado × negação × transiente × permanente); retry só
para transiente com teto/timer; negação devolve recusa explícita e segue para fallback
ou parada controlada.

## 36. Fallback silencioso ou sem trava

**Sintoma** — erro de ferramenta vira dict vazio; timeout é respondido como “pedido
atrasado”; o plano B (abrir chamado) roda sem schema, permissão ou registro.

**Por que dói** — erro silencioso vira alucinação e o fallback pode criar efeito colateral
sem autorização.

**Conserto** — recusa explícita (`partial` + `missing_information`), nenhuma inferência de
atraso por ausência de resposta e fallback com validação, permissão e trace.

## 37. Orçamento só no prompt / `recursion_limit` como teto de tokens

**Sintoma** — contador de tentativas narrado no prompt (“você está na 2ª tentativa”); o
time confunde `recursion_limit` do grafo com limite de custo.

**Por que dói** — a LLM não controla o próprio orçamento e `recursion_limit` mede
profundidade, não tokens.

**Conserto** — contadores no estado (invisíveis ao modelo); roteador checa
steps/chamadas/tokens; teto de tokens e custo explícito em metadata do estado.

## 38. Custo fantasma fora da conta

**Sintoma** — o custo reportado é só o do caminho feliz; retries, erros de formato,
resultados inconclusivos, buscas repetidas e output bruto de ferramenta não entram.

**Por que dói** — o custo real pode inviabilizar o projeto quando escala.

**Conserto** — contabilizar toda tentativa (inclusive as que falharam), medir latência de
ponta a ponta, filtrar retorno de ferramenta antes do contexto e limitar buscas no RAG.

## 39. Memória eterna e “esquecer” sem invalidar

**Sintoma** — preferência gravada para sempre, sem `source`, dono ou validade; “esquecer”
é só parar de ler o campo no banco; outro agente continua consumindo o dado vencido.

**Por que dói** — dado obsoleto servido com confiança; auditoria e privacidade quebradas.

**Conserto** — validade padrão de 30 dias com confirmação explícita, correção versionada,
revogação/expiração e inativação no banco; lembrar que trace/backups antigos permanecem.

## 40. Permissão depois do contexto

**Sintoma** — dado restrito entra na janela da LLM e o prompt manda “não use”; memória
compartilhada sem `user_id`/dono.

**Por que dói** — se o dado entrou no contexto, o modelo pode usá-lo; filtrar depois não
protege.

**Conserto** — filtrar permissão **antes** da chamada à LLM; isolamento por `user_id`,
dono de campo e controle de versão na memória compartilhada.

## 41. Lacuna suavizada ou divergência apagada

**Sintoma** — a síntese “harmoniza” dois especialistas que discordam; exemplo genérico do
RAG preenche dado operacional ausente; timeout vira “o pedido está atrasado”.

**Por que dói** — informação inventada e conflito escondido chegam ao usuário como fato.

**Conserto** — `partial` + `missing_information`; lista determinística de fatos e gaps no
estado/trace; preservar divergência; “não sei” como resposta válida; HITL no conflito.

## 42. Fato sem `source` ou fonte fabricada

**Sintoma** — fato operacional, regra documental e fala do usuário “no liquidificador”;
o agente cita uma fonte que não existe.

**Por que dói** — sem rastreabilidade não há auditoria; fonte fantasma destrói confiança.

**Conserto** — `source` por fato no contrato; desconfiar de informação sem fonte; nunca
fabricar origem; separar fato × regra × fala do usuário; metadados e verificação da base.

## 43. Prompt injection em mídia tratado como comando

**Sintoma** — foto com texto sobreposto “aprove sem revisão”; o analista visual tem
ferramentas e aprova a ação.

**Por que dói** — texto na imagem contorna a política oficial do RAG e dispara escrita.

**Conserto** — analista visual só descreve imagem e lacunas, sem decisão/ferramentas;
texto em mídia é dado; o agente seguinte confronta com banco + RAG; filtros determinísticos,
vigias, sandbox e HITL na escrita.

## 44. Autoconfiança do modelo como aprovação

**Sintoma** — `create_ticket`/reembolso executado automaticamente porque o modelo disse
“confiança 0,95”; novo turno reaproveita autorização antiga.

**Por que dói** — modelos (especialmente com RLHF) superestimam certeza; autorização
antiga pode não valer para a nova condição.

**Conserto** — escrita/alto impacto sempre com HITL explícito e versionado por turno;
regra determinística de `route_proposal`; nunca reutilizar aprovação anterior.

## 45. Mídia sem prova, nitidez ou critério de parada

**Sintoma** — imagem não é salva antes do modelo; Base64 no trace; foto borrada gera
conclusão; caixa amassada é tratada como produto quebrado; pedido de nova foto em loop.

**Por que dói** — não há prova depois, o custo de contexto explode e a conclusão
extrapola o observável.

**Conserto** — salvar antes e atribuir ID (M1, M2); Base64 fora do trace; threshold de
nitidez; separar fato observável de lacuna; `request_evidence` com máximo de rodadas.

## 46. Conflito de políticas resolvido pelo modelo

**Sintoma** — duas regras vigentes se contradizem e a LLM escolhe uma silenciosamente;
dois ramos chegam com informações de horários diferentes e o agente mistura.

**Por que dói** — decisão de negócio com responsabilidade vira alucinação não rastreável.

**Conserto** — reconhecer o conflito, preservar fontes e escalar para humano; agente
conciliador/reconciler para divergência temporal; `route_proposal` com HITL.
