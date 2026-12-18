# Rubrica de decisões

Uma decisão é uma escolha que **poderia ter sido diferente** e que muda o resultado,
o custo ou o risco. Não é toda linha de código. O teste: se você trocasse por outra
opção plausível, alguém notaria? Se sim, vira ficha.

## As dez categorias

Use a categoria para achar buracos. Um guia só com "prompt" e "modelo" provavelmente
não discutiu dados, segurança, custo nem agentes.

| Categoria | Pergunta típica | Exemplo |
| --- | --- | --- |
| **Dados** | o que entra, como é dividido, o que é gabarito? | separar exemplos do teste; indexar título + corpo |
| **Avaliação** | como sabemos que melhorou? | top-1 vs top-k; frontier slice; MRR |
| **Prompt** | o que o modelo precisa saber e em que formato? | ICIO, tags, schema, few-shot |
| **Modelo** | qual modelo, tamanho, temperatura, provider? | small vs base; modelo só em inglês; temp 0 |
| **Recuperação** | o que indexar, como buscar, quantos trazer? | chunk por cláusula; K=3; filtro por metadado |
| **Schema** | qual a forma da saída e o que a valida? | `Literal`, Pydantic, fallback |
| **Segurança** | o que vem de fora e o que ele pode fazer? | dado ≠ instrução; escape de tags; injeção |
| **Custo** | quanto custa por chamada, por pergunta, por mês? | tokens de entrada/saída; projeção; cache |
| **Operação** | como isso roda, falha e é observado? | retry, trace, limite, sessão, métrica |
| **Agentes** | o que o modelo pode propor, o que a aplicação autoriza e como o loop para? | catálogo de ferramentas, flag `allowed`, validação pré-execução, roteador e limites, fallback, memória, lacunas, HITL |

## Anatomia da ficha

```markdown
### D<categoria>.<n> — Título com verbo

**Decisão** — o que foi escolhido, em uma frase acionável.
**Por quê** — o problema que resolve e o mecanismo que sustenta.
**Preço** — tokens, latência, complexidade, perda de generalidade ou risco residual.
**Evidência** — o número, teste ou trecho que sustenta a escolha, com a tag de origem.
**Quando rever** — o sinal de que o contexto mudou.
```

### O que faz uma ficha boa

- **Decisão** tem verbo e escopo: "filtrar por metadado **antes** do ranking", não
  "metadado".
- **Por quê** explica o mecanismo: "o plano não está no texto, então o vetor não pode
  separá-lo".
- **Preço** é honesto: "a busca fica serializada", "o prompt cresce 145 tokens".
- **Evidência** é verificável: um placar, um `assert`, um trecho de saída. Se não há,
  diga `[não medido]` e explique o que mediria.
- **Quando rever** é específico: "quando o acervo crescer", "se o provedor mudar o
  cache", "se a fila de revisão ficar cara".

### O que faz uma ficha ruim

| Ruim | Problema | Correção |
| --- | --- | --- |
| "Usamos temperature=0 porque é melhor." | não explica o trade-off | "temperature=0 reduz variação; não garante determinismo; para classificação, o custo é baixo" |
| "Optamos pelo modelo maior." | decisão sem preço | incluir acerto, latência e custo dos dois |
| "Filtramos por plano." | falta o antes/depois | mostrar vazamento 1,00 → 0,00 |
| "Não foi possível medir." | vazio | dizer o que mediria, com qual dado e métrica |
| "A arquitetura é escalável." | adjetivo | número: p95, custo/mês, throughput |

## Tags de evidência

Use sempre uma. A tag protege o leitor de confundir resultados.

- `[medido]` — você rodou e tem a saída/tabela.
- `[relatado]` — o número vem do texto do material original, não desta execução.
- `[critério]` — é um `assert`/limiar de aceite, não um resultado.
- `[bancada]` — artefato de execução anterior, reavaliado com a função do código.
- `[estimado]` — cálculo derivado (ex.: projeção mensal a partir do custo médio).
- `[não medido]` — a decisão existe, mas a evidência ainda não. Diga o que mediria.

Num guia, a proporção saudável é maioria `[medido]`/`[relatado]`/`[bancada]`, poucos
`[estimado]` e `[não medido]` só onde for honesto. Um `[critério]` nunca vira resultado.

## Quantas fichas?

- **Demo de aula:** 15–40. Uma a cada bloco relevante; não uma por linha.
- **Guia de várias aulas:** 100–180. O catálogo do apêndice pode ser um subconjunto.
- **Código de produção:** 10–30 no `DECISIONS.md`. Só o que alguém questionaria numa
  revisão.

Se houver muitas fichas sobre a mesma categoria, agrupe: uma ficha "como avaliamos"
pode cobrir três decisões menores.

## Perguntas para descobrir decisões

Ao ler o código, procure:

1. O que foi **fixado** (versão, seed, modelo, temperatura)? Por quê?
2. O que foi **deixado de fora** (parser, validação, retry)? Por quê?
3. Onde há um **número mágico** (K, 2048 tokens, 0.5, 30 linhas)? De onde veio?
4. Onde o código **se protege** (try/except, assert, fallback)? De qual falha?
5. Onde o código **copia** uma estrutura do domínio (cláusula, coluna, campo)? Por quê?
6. Onde o código **poderia** ter usado uma solução mais simples? Por que não usou?
7. Onde há **custo** escondido (chamada dentro de tool, reenvio de histórico, imagem)?
8. Onde a **ordem** importa (filtro antes do ranking, validação antes da execução, permissão antes do contexto)?
9. Quem **autoriza** a ação — modelo ou aplicação? Onde está a flag `allowed` e o que acontece na negação?
10. Como o loop **para** (steps, chamadas, tokens, tempo) e onde vivem os contadores?
11. O que acontece quando a ferramenta **falha**: é erro de dado, negação, transiente ou permanente? Tem retry certo e fallback validado?
12. O que a **memória** guarda, por quanto tempo (30 dias?), com qual fonte e quem pode ler?
13. O que o sistema **não sabe** e como isso viaja (gaps, `missing_information`, `partial`)? Toda afirmação tem `source`?
14. Ações de **escrita/alto impacto** passam por humano, com aprovação versionada e sem reutilizar autorização antiga?

## Exemplo completo (de outro domínio)

```markdown
### D4.6 — Um chunk por cláusula, não por tamanho fixo

**Decisão** — cortar o texto entre títulos de cláusula, mantendo o Anexo I inteiro.
**Por quê** — cada cláusula é uma cobertura com o seu valor; um corte por 500
caracteres atravessa assuntos e mistura valores de coberturas diferentes no mesmo vetor.
**Preço** — depende de o PDF preservar a marca estrutural; se o layout mudar, o chunking
quebra e o assert avisa.
**Evidência** — 16 chunks por plano, 48 no total; hit@3 0,82 e MRR 0,67 `[medido]`.
**Quando rever** — se o documento perder a estrutura ou se o Anexo I ficar grande demais.
```
