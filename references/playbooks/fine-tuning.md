# Playbook — fine-tuning

## Quando usar

Quando prompt + schema + few-shot não bastam, há dados rotulados e o comportamento
desejado é estável (formato, extração, tom). Fine-tuning não conserta prompt ruim nem
dado ausente.

## Decisões típicas

1. **Definir o alvo como estado final**, não como “último ato”. Em documento com cadeia de
   alterações, a referência é o resultado de aplicar todos os atos.
2. **Gerar pares a partir de fatos**, não de uma segunda leitura do texto. A referência
   não deve herdar o erro de outro modelo.
3. **Reservar uma família/variação para o teste.** Se o layout do teste aparece no treino,
   o número mede memorização.
4. **Excluir exemplos longos em vez de truncar.** O corte no fim remove a resposta.
5. **QLoRA.** Base congelada em 4 bits, adaptador de posto baixo, `completion_only_loss`
   para treinar só na resposta.
6. **Medir o base antes.** A linha de base é o modelo sem adaptador, no mesmo teste.
7. **Comparação pareada.** Adaptador desligado/ligado no mesmo objeto, mesmos prompts,
   mesma geração; refaça o “desligado” após o treino.
8. **Bateria de regressão.** Tarefa próxima, fora do domínio, entrada malformada,
   segurança/recusa. O que não podia piorar precisa ser medido.
9. **Separar tom, fatos e vazamento.** Um tom bom pode esconder um fato inventado.
10. **Decisão de produção multidimensional.** Qualidade por tipo + custo fixo + custo
    variável + revisão + erro + volume de equilíbrio.

## Aprendizados do caso LLM/SLM (QuantumCommerce)

Números dos notebooks 1 e 2 `[relatado]`; quando o número é específico, o bullet diz de
qual execução veio. O que generaliza está em negrito.

- **Alvo enxuto quando não há referência.** No notebook 2, o SLM foi treinado a devolver
  só a classe (sem comentário) porque não existia comentário humano de referência.
  Treinar um comentário fixo por classe ensina o modelo a repetir uma frase, não a
  explicar o caso.
- **Calibração por curva, em validação.** No notebook 2, treinar uma vez até 90 passos e
  avaliar em checkpoints regulares deu 45% → 85% → 98,3% → 98,3% `[relatado]`. O ponto de
  parada é onde a acurácia estabiliza; a loss caindo para ~0,0006 é memorização, não
  ganho.
- **Base × adaptador no mesmo prompt.** Compare o base com o mesmo prompt e a mesma
  decodificação. Se o base falhar o formato (por exemplo, porque o prompt de fine-tuning
  não mostra o JSON), o zero mede contrato, não classificação; reporte “JSON válido” à
  parte. No notebook 2, o base zero-shot ficou em 45% e o adaptador em 98,3% `[relatado]`;
  no notebook 1, o base com o prompt de FT deu zero de JSON válido `[relatado]`.
- **1,7B é o piso prático para taxonomia sutil.** No notebook 2, o 1,7B + QLoRA chegou a
  98,3% `[relatado]` em 7 min de T4; no notebook 1, o 0,6B ajustado ficou em 61,7%
  `[relatado]` e não superou o baseline. **Escolher o porte é uma decisão de custo.**
- **T4 exige fp16, não bf16.** Se a TRL converter o adaptador para bfloat16, force os
  parâmetros treináveis para float32; `fp16=True`, `bf16=False`.
- **Dependências quebram o treino.** Trave `pyarrow` na versão do ambiente e remova
  `torchao` se o import do PEFT falhar. Registre o conserto — em produção isso vira risco
  de manutenção.
- **Custo/tempo depende do modelo e do ambiente.** No notebook 2, 1,7B em T4 levou ~7 min;
  no notebook 1, 0,6B em CPU levou ~90 min `[relatado]`. **Meça no ambiente em que o
  número será usado; “treina em minutos” sem ambiente é afirmação vazia.**
- **Não calibre no teste.** O notebook 2 avaliava no `df_test` durante o treino (o
  template permitia). Se fizer isso, diga explicitamente e mantenha uma validação limpa
  para a estimativa honesta.

## Métricas

| Pergunta | Métrica |
| --- | --- |
| o adaptador melhorou a tarefa? | tarefas aceitas (todos os campos) |
| onde erra? | campos corretos por campo |
| o treino convergiu? | perda (diagnóstico, não decisão) |
| o comportamento regrediu? | preservado/degradado/melhorado por caso |
| o tom mudou? | marcadores despojados/formais |
| os fatos foram preservados? | fração de valores-chave presentes |
| vazou valor do treino? | valores do catálogo fora do prompt |
| compensa em produção? | custo mensal e custo por tarefa aceita |

## Armadilhas

- **Perda caindo = sucesso.** Ela só mostra ajuste aos exemplos de treino. Perda de
  0,0006 com acurácia parada é memorização.
- **Teste contaminado.** Família de redação do teste no treino invalida a conclusão.
- **Calibrar no teste.** Avaliar o checkpoint no conjunto de teste durante o treino
  transforma o teste em validação; o número final fica otimista.
- **Base com formato inválido.** Se o modelo base falha o JSON, o zero mede contrato,
  não classificação. Reporte JSON válido separado e use o mesmo prompt nos dois.
- **Amostra pequena.** Com 12 documentos, um documento vale 8,3 pontos.
- **Sem regressão.** O adaptador pode melhorar o alvo e piorar segurança/formato.
- **Critério depois da tabela.** Vira justificativa, não critério.
- **Custo só por documento.** Ignora investimento, hospedagem, revisão e erro.
- **“Treina em minutos” sem ambiente.** CPU pode ser 10× mais lento que T4; meça.
- **Comentário fixo por classe.** Não é explicação; é o rótulo com mais palavras.

## Critério de saída

- [ ] Alvo e referência definidos e auditados.
- [ ] Alvo enxuto (só a classe) quando não há comentário de referência.
- [ ] Base e adaptador medidos no mesmo teste, com o mesmo prompt e decodificação.
- [ ] JSON válido e acurácia reportados em colunas separadas.
- [ ] Calibração de passos feita em validação, com curva por checkpoint.
- [ ] Tarefa aceita + campos corretos.
- [ ] Regressão e reversibilidade.
- [ ] Tom/fatos/vazamento separados quando o alvo é estilo.
- [ ] Tempo e custo medidos no ambiente real (T4, CPU, MPS).
- [ ] Custo e volume de equilíbrio.
