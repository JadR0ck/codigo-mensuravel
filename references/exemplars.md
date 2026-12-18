# Exemplares

Dois guias prontos servem de referência de forma. Não copie o conteúdo: extraia o padrão.

## Volume 1 — Knowledge Management

**Arquivo:** `Guia das Decisões de Código — Aulas 1 a 6.pdf`, na pasta `codigos` da aula
de Knowledge Prompt Engineering.

**O que ele demonstra bem:**

- capítulo que agrupa vários notebooks por problema, não por arquivo;
- ficha de decisão com decisão, por quê, preço, evidência e quando rever;
- placar de versões com acurácia, tokens e custo na mesma tabela;
- separação entre “o que medimos” e “o que o texto relata”;
- apêndice com catálogo reverso, glossário e checklist.

**Ficha para imitar:**

```markdown
### D1.19 — Declarar as categorias e a precedência no prompt

**Decisão** — o manual entra inteiro no system e a tarefa manda seguir sua ordem.
**Por quê** — o modelo não conhece as seis categorias nem a regra de desempate.
**Preço** — 505 tokens de entrada por aviso, contra 62 do v0.
**Evidência** — v0 0/20 válidas; v1 20/20 válidas e 18/20 acertos `[medido]`.
**Quando rever** — o manual mudar por cliente.
```

## Volume 2 — Generative Models

**Arquivo:** `Guia das Decisões de Código — Generative Models.pdf`, na pasta `codigos` da
aula de Generative Models.

**O que ele demonstra bem:**

- tags de origem (`[relatado]`, `[critério]`, `[bancada]`) quando não há output salvo;
- reavaliação de um artefato de bancada em vez de confiar no resumo pronto;
- tabela de compressão com memória, tokens/s, PPL e tarefa no mesmo lugar;
- capítulo de métricas mostrando que quatro medidas dão quatro ordens diferentes;
- figuras geradas a partir de dados, com legenda e fonte.

**Ficha para imitar:**

```markdown
### D5.16 — Um critério que só mede qualidade e memória escolhe um modelo lento

**Decisão** — perda máxima de 1 ponto e memória máxima de 8 GiB.
**Por quê** — com esses eixos, só fp16 e int8 atendem; o int8 ocupa menos memória e
melhora 0,4 ponto.
**Preço** — o int8 gera a 5,2 tokens/s contra 18,2 do fp16, 3,5× mais lento; a vazão
ficou fora do critério.
**Evidência** — bancada de 321 documentos, 1.605 campos `[bancada]`.
**Quando rever** — se a vazão entrar no requisito.
```

## O que copiar de ambos

1. **Abertura de capítulo** com “Neste capítulo” e “O que a aula mede”.
2. **Uma ficha a cada 1–2 blocos de código.**
3. **Tabela de versões** com qualidade + custo.
4. **Fechamento** com 3–5 lições, não um resumo.
5. **Apêndice** com catálogo, glossário e nota sobre os números.

## O que não copiar

- Números de outro domínio como se fossem do seu.
- Estrutura de capítulo idêntica quando o problema pede outra ordem.
- Figuras decorativas sem dados.
- Tom de “aula” quando o público é executivo; ajuste o registro, preserve o rastro.
