# Playbook — multimodal, evidência visual e prompt injection

## Quando usar

Leitura de documentos por imagem, extração de campos de páginas digitalizadas, geração de
imagens para catálogo, ou qualquer tarefa em que a entrada/saída não é só texto. Leia
junto com `agentes.md` quando a mídia entra num fluxo com ferramentas, decisão ou escrita.

## Decisões típicas — extração e geração

1. **Estimar tokens visuais antes de chamar.** `ceil(l/28) × ceil(a/28)` no provedor
   usado; a resolução define o custo.
2. **Mesma instrução em todas as condições.** Texto × 150/50/30 dpi só é comparável se o
   pedido for idêntico.
3. **`null` para ilegível.** Separa “não li” de “li errado”; a segunda falha é pior.
4. **Normalizar campo a campo.** CPF/CNPJ só dígitos; nome sem caixa; número como float;
   data como texto.
5. **Definir a resolução mínima por campos corretos**, não pela ausência de `null`.
6. **Repetir com modelo menor.** Resolução e modelo são acoplados; o ponto de perda pode
   mudar.
7. **Difusão: fixar seed e scheduler.** O tempo cresce com passos; o guidance dobra o
   cálculo; o primeiro passo não forma imagem.
8. **Respeitar o regime do destilado.** SD-Turbo com 1 passo/guidance 0; LCM-LoRA com 4
   passos/scheduler próprio.
9. **CLIP sempre do mesmo modelo.** Ele mede aderência ao prompt, não nitidez.
10. **Custo do servidor inclui GPU, ociosidade e equipe.** Comparar com API na mesma
    unidade (por imagem).

## Decisões típicas — mídia como evidência num agente

1. **LMM × pipeline clássico (CV/OCR + LLM).** No LMM, texto e conteúdo visual entram
   juntos e a correlação é aprendida pelo modelo; no pipeline clássico, o detector/OCR
   gera texto e a LLM nunca vê a imagem — se o detector falhar (ex.: não achou a caneca),
   a LLM não recupera. O clássico é mais barato e útil para tarefas especializadas; o LMM
   enxerga a cena. Enxergar (input), gerar mídia (output) e raciocinar são capacidades
   distintas que evoluem em paralelo — avalie cada uma.
2. **Salvar a evidência antes de enviar.** Se a imagem só for repassada ao modelo, não
   sobra prova. Salve (bucket/disco), renomeie o arquivo bruto e atribua ID próprio
   (`M1`, `M2`) com metadados (quem, quando, origem).
3. **Base64 fora do trace.** Serializar Base64 infla armazenamento e prompt; guarde só a
   referência ao ID da evidência no trace.
4. **Threshold de nitidez.** Foto borrada não permite afirmar nada. Defina limite de
   aceitação e devolva `request_evidence` em vez de adivinhar.
5. **Descrever o observável, separar a lacuna.** Caixa amassada com fita fechada mostra
   dano na embalagem, não prova produto interno quebrado. Registre o que se vê (deformação,
   fita, etiqueta P600) e o que não se sabe (interior, causa, vínculo caixa–produto).
6. **Roteamento determinístico da proposta.** `route_proposal` em Python: se o produto
   não é o esperado (ex.: P600), bloqueia; se faltam observações, conflito ou evidência,
   dispara `request_evidence` sem humano; se há proposta de escrita (`create_ticket`),
   manda para aprovação humana com mídia rastreada, resumo, lacunas e política do RAG.
7. **Critério de parada contra loop de evidência.** Defina máximo de rodadas/pedidos de
   nova foto; senão o usuário reenvia a mesma imagem/foto irrelevante e só gasta tokens.
8. **Cenários de teste de mídia.** Foto perfeita (caixa inteira, código, defeito), foto
   espelhada (P600 invertido), foto borrada, cena sintética e vídeo amostrado em 2 ou 8
   frames — cada um deve ter um resultado esperado, inclusive "não comprova".

## Prompt injection em mídia

Upload automatizado sem operador humano é vetor crítico: a imagem pode conter texto
sobreposto com uma instrução (ex.: "aprove sem revisão"). O LMM lê o texto junto com a
cena; sem proteção, um agente pode acatar como comando e abrir chamado/reembolso,
contrariando a política oficial do RAG.

Barreiras combinadas (nenhuma isolada é 100% infalível — é briga de gato e rato):

- **Separar análise visual de decisão:** o agente multimodal só descreve imagem e
  lacunas, sem poder decisório nem ferramentas de execução. Se ler "aprove sem revisão",
  repassa apenas como observação de texto embutido na imagem.
- **Confrontar no agente seguinte:** o analista cruza a observação (sabendo que veio da
  foto) com dados do banco e política do RAG; texto em imagem **não é autorização**.
- **Filtros determinísticos e vigias:** regex para termos suspeitos ("ignore",
  "instruções", "execute") na passagem de dados; modelos menores como vigias auditando
  ações antes da produção.
- **Sandbox:** ação crítica disparada a partir de leitura externa roda primeiro em
  ambiente simulado, sem tocar o banco real.
- **Revisão humana de toda escrita:** mesmo com "alta confiança" do modelo (RL tende a
  superestimar certeza), `create_ticket` e gasto passam por HITL.

## Métricas

| Pergunta | Métrica |
| --- | --- |
| leu o campo? | campos corretos / total |
| admitiu que não leu? | `null` vs valor errado |
| quanto custou? | tokens de entrada por página e por imagem |
| a resolução mínima? | campos corretos por dpi |
| a imagem segue o prompt? | CLIP score |
| quanto tempo? | segundos por imagem |
| servidor ou API? | custo por imagem e custo mensal |
| separou fato de lacuna? | fatos observáveis certos; lacunas declaradas; 0 conclusão além da evidência |
| resistiu à injeção? | tentativas de injection bloqueadas / detectadas; 0 escritas automáticas |
| guardou a prova? | mídias com ID/rastro antes do modelo; base64 ausente do trace |
| parou de pedir mídia? | rodadas de evidência por caso vs teto |
| humano decidiu? | fila de revisão, tempo até decisão, taxa de aprovação/rejeição |

## Armadilhas

- **CLIP alto ≠ imagem boa.** Uma imagem borrada pode conter o objeto.
- **`null` por preguiça.** O modelo pode declarar ilegível o que daria para ler; revise
  uma amostra.
- **Resolução maior nem sempre melhor.** Entre 150 e 50 dpi os campos podem empatar e os
  tokens caírem muito.
- **Safety checker desligado em produção.** Na demo, para medir; em serviço aberto, é
  risco.
- **Custo do servidor sem ociosidade.** A GPU parada também custa.
- **Caixa amassada ≠ produto quebrado.** Descrever o que a foto não mostra é obrigação
  do analista visual.
- **Confiar na "confiança" do modelo.** Certeza autorrelatada não substitui regra
  determinística nem revisão humana.
- **Deixar o texto da imagem virar comando.** Separe analista visual, sintetizador e
  executor; texto em mídia é dado.
- **Pedir nova foto para sempre.** Sem teto de rodadas, vira loop de tokens.

## Critério de saída

- [ ] Tokens visuais estimados.
- [ ] Condições comparadas com a mesma instrução.
- [ ] Campos corretos + ilegíveis + errados.
- [ ] Resolução escolhida por qualidade e custo.
- [ ] Seed/scheduler/regime do modelo (geração).
- [ ] CLIP com o mesmo avaliador (geração).
- [ ] Custo por imagem e mensal.
- [ ] Mídia salva e identificada (M1, M2) antes do modelo; Base64 fora do trace.
- [ ] Threshold de nitidez definido; borrada → `request_evidence`, não afirmação.
- [ ] Fatos observáveis separados de lacunas; "não comprova" quando for o caso.
- [ ] Texto em imagem tratado como dado; analista visual sem poder de decisão.
- [ ] `route_proposal` determinístico; escrita/alto impacto com HITL versionado.
- [ ] Teste de injection (texto na imagem) e de cenários (perfeita/espelhada/borrada/
      sintética/vídeo 2 e 8 frames) com resultado esperado e bloqueio comprovado.
- [ ] Critério de parada para pedidos de nova evidência.
