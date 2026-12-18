# Playbook — representação de texto

## Quando usar

Classificação de texto, recuperação lexical, comparação de frases ou a primeira aula de
uma disciplina de modelos generativos. Antes de chamar um LLM, vale saber qual
representação resolve e qual não resolve.

## Decisões típicas

1. **Contagem × TF-IDF.** Contagem para linha de base interpretável; TF-IDF quando termos
   comuns dominam e termos raros importam.
2. **Vocabulário controlado.** Stop words explícitas, `strip_accents`, n-gramas quando o
   domínio tem termos compostos.
3. **Avaliação top-1.** Para recuperação, o top-1 é o que entraria no contexto. Registrar
   a posição, não só o acerto.
4. **Embedding estático.** Um vetor por palavra, média das palavras para a frase. Não
   modela ordem, negação nem homônimo.
5. **Self-attention.** Um vetor por ocorrência, pela última camada. Comparar ocorrências
   dentro da mesma frase; não afirmar que “a atenção resolve” sem medir heads.
6. **API.** A representação sai do código e vira prompt; o trabalho vai para a descrição
   da tarefa e a avaliação.
7. **Contrato de saída.** JSON com campos e tipos; limpar cerca de código; medir quantas
   respostas o parser lê.

## Métricas

| Pergunta | Métrica |
| --- | --- |
| classificação | precisão, recall, F1, matriz de confusão |
| recuperação | top-1, top-k, posição |
| sentido | cosseno entre frases/vetores |
| contexto | cosseno entre ocorrências da mesma palavra |
| atenção | fração de heads que separam as referências |
| contrato | respostas lidas por `json.loads`, antes/depois da limpeza |

## Armadilhas

- **Palavra em comum não é sentido.** O TF-IDF acerta o glossário que repete termos e
  erra a paráfrase.
- **Embedding estático não tem contexto.** “Banco” de praça e banco financeiro têm o
  mesmo vetor.
- **Atenção é heterogênea.** A média dos heads fica perto da metade; alguns separam, muitos
  gastam atenção em `[CLS]`/`[SEP]`.
- **Temperatura e top_p estão saindo** dos modelos de raciocínio. Não escreva código que
  depende deles sem testar o modelo atual.
- **`max_tokens` trunca, não resume.** Leia `stop_reason`.

## Critério de saída

- [ ] Baseline lexical medida no mesmo conjunto.
- [ ] Top-1 e erro por tipo registrados.
- [ ] Embedding comparado com a linha de base.
- [ ] Contexto demonstrado com duas frases, não com uma.
- [ ] Contrato JSON com contagem de parse.
- [ ] O que não foi medido está explícito.
