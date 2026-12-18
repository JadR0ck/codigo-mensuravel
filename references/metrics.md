# Escolha de métrica

A pergunta não é “qual é a melhor métrica?”, é **“qual pergunta esta métrica responde e
qual ela não responde?”**. Escolher a métrica é escolher o que o sistema vai otimizar.

## Árvore de decisão

```
A saída é...
├── um valor de lista fechada (classe, categoria, ID)
│   └── exact match + matriz de confusão / F1 por classe
├── um texto livre com referência
│   ├── se a ordem importa → ROUGE-L
│   ├── se só as palavras importam → F1 por token
│   └── se a fidelidade importa → LLM juiz com critério + amostra humana
├── uma resposta apoiada em contexto (RAG)
│   └── recall + precision (busca) e faithfulness + relevancy (geração)
├── uma extração de campos
│   └── campos corretos por campo + tarefa aceita (todos os campos)
├── um ranking de recuperação
│   └── hit@K + MRR + vazamento de grupo
├── uma imagem gerada
│   └── CLIP score + tempo + revisão humana (CLIP não mede nitidez)
├── um modelo comprimido
│   └── memória + tokens/s + TTFT + tarefa (nunca PPL sozinha)
└── uma execução de agente
    └── trace: passos, tokens, latência, custo, acerto da tool
```

## Tabela de decisão

| Métrica | Responde | Não responde | Quando usar |
| --- | --- | --- | --- |
| **Exact match** | o valor é idêntico ao gabarito? | qualidade de texto livre | classe, ID, campo fechado |
| **F1 por token** | quantas palavras coincidem? | ordem, negação, fato trocado | texto livre com referência, como diagnóstico |
| **ROUGE-L** | a ordem das palavras coincide? | sentido, sinonímia | texto livre; sempre ≤ F1 no mesmo par |
| **LLM juiz** | o texto atende ao critério? | cobertura, consistência absoluta | fidelidade, estilo, critério escrito |
| **hit@K** | o trecho certo veio entre K? | posição, qualidade da resposta | retrieval |
| **MRR** | em que posição veio? | se a resposta usou o trecho | retrieval, quando o topo importa |
| **Campos corretos** | quantos campos batem? | se o documento é aceito | extração, diagnóstico |
| **Tarefa aceita** | todos os campos batem? | onde está o erro | extração, decisão tudo-ou-nada |
| **PPL** | quão provável é a referência? | JSON válido, propagação de erro | alarme grosseiro de compressão |
| **CLIP score** | a imagem contém o prompt? | nitidez, estética, anatomia | difusão, comparação relativa |
| **Memória/tokens/s** | custo e vazão | qualidade | compressão, produção |
| **Trace** | o que aconteceu em cada passo | se a resposta está certa | agentes, tools |

## Regras de ouro

1. **Declare a métrica junto com o número.** “60%” sem “acurácia de classe” é ambíguo.
2. **Não colapse métricas incompatíveis em uma média.** Uma resposta pode liderar F1 e
   ser a pior na fidelidade; a média esconde a decisão.
3. **Use um portão e uma nota.** JSON válido é portão; a qualidade do conteúdo é outra
   medida.
4. **Recorte por grupo.** Fronteira, tema visto/inedito, tipo de documento, tabela × prosa.
   A média esconde o caso que dói.
5. **Meça o custo da avaliação.** Juiz por LLM custa chamada por item; amostre.
6. **Escreva o critério de aceite antes de ver o resultado.** Depois, ele vira
   justificativa.
7. **Nenhuma métrica substitui a leitura de alguns casos.** Os números dizem onde olhar;
   não dizem o que o cliente sente.
8. **Com n pequeno, reporte intervalo e teste pareado.** 60 casos produzem IC largo; use
   Wilson e McNemar antes de chamar dois acertos de “vitória”.

## Exemplos que o guia da disciplina deixou

- **Exact match × F1:** a resposta B copia a referência, troca dois fatos e lidera F1/
  ROUGE (0,96); a resposta A parafraseia corretamente e fica em último (0,18). A métrica
  de sobreposição premia o erro.
- **PPL × tarefa:** remover 2 de 36 camadas sobe a PPL 4% (1,54 → 1,60) e derruba os
  campos corretos de 94,2% para 41,4%. A PPL não vê a propagação do erro.
- **CLIP × nitidez:** o CLIP score mede presença do que o prompt descreve; uma imagem
  borrada pode pontuar alto.
- **Critério × decisão:** um critério que só mede qualidade e memória escolheu o int8,
  que é 3,5× mais lento que o fp16. A vazão era um eixo ausente.

## Como apresentar

Em relatório ou guia:

```markdown
| Condição | Métrica principal | Métricas de diagnóstico | Custo |
| --- | --- | --- | --- |
| v2 few-shot | 20/20 acertos | 14/14 fronteira | 650 tok. entrada, US$ 39,72/mês |
```

Sempre inclua:

- a **métrica principal** que decide;
- pelo menos uma **métrica de diagnóstico** (fronteira, por tipo, posição);
- **custo** (tokens, tempo, memória ou dinheiro);
- a **fonte/etiqueta** de cada número.
