# Publicação e QA do guia

Um guia comentado é um artefato de software: tem build, sumário, páginas, figuras e
metadados. Estes são os defeitos que aparecem com mais frequência e como detectá-los
antes de entregar.

## Antes de gerar

- [ ] Mapa de capítulos definido por problema, não por arquivo.
- [ ] Inventário de fontes: notebook, célula, output, JSON, texto.
- [ ] Toda afirmação numérica tem etiqueta (`[medido]`, `[relatado]`, `[critério]`,
      `[bancada]`, `[estimado]`, `[não medido]`).
- [ ] Figuras geradas a partir de dados rastreáveis; nenhuma figura inventada.
- [ ] Nomes de empresas/pessoas fictícios consistentes.
- [ ] Título, subtítulo, rodapé e metadata do volume corretos (não herdados do anterior).

## Sumário e navegação

- [ ] Cada entrada do sumário tem um `id`/âncora.
- [ ] A busca da página usa o **título/cabeçalho**, não uma menção no corpo. “Quem faz o
      quê” pode aparecer no capítulo 0 e roubar a página do capítulo 2.
- [ ] Prefira buscar pelo kicker (“AULA 2 ·”) ou pelo número (“2.1 Título”), não pela
      frase solta.
- [ ] Faça dois passes: renderiza, encontra as páginas, regera o sumário, confere de novo.
- [ ] Números de página no sumário são os da renderização final, não do primeiro passe.
- [ ] Bookmarks do PDF apontam para as mesmas páginas.

## Quebras de página

- [ ] Tabela longa pode atravessar páginas, com `thead` repetido; tabela curta não quebra.
- [ ] Código curto não quebra; código longo pode quebrar, mas a legenda deve ficar com o
      primeiro pedaço.
- [ ] Fichas de decisão não quebram no meio (`break-inside: avoid`).
- [ ] Figuras não quebram; se não couber, a legenda não fica órfã.
- [ ] Nenhuma página com menos de ~55% de conteúdo, exceto fim de capítulo.
- [ ] Nenhuma página quase vazia (menos de 80 caracteres).

## Código e tipografia

- [ ] Blocos de código usam `pre-wrap`; nada é cortado na margem.
- [ ] Nenhum `**negrito**` de Markdown aparece literal no HTML.
- [ ] Nenhum `$...$` de LaTeX aparece literal.
- [ ] Acentos e `ç` renderizam no corpo e no código.
- [ ] Rodapé e cabeçalho não se sobrepõem ao conteúdo.
- [ ] Fonte de código legível a 100% (≥7,2pt no A4).

## Figuras e tabelas

- [ ] Figuras têm legenda com fonte e etiqueta.
- [ ] Tabelas têm caption, cabeçalho e unidade.
- [ ] Números alinhados à direita; texto à esquerda.
- [ ] Nenhuma célula cortada; nomes longos quebram.
- [ ] Cores de gráfico distinguem categorias e têm legenda.

## Metadados e entrega

- [ ] `title`, `author`, `subject`, `keywords` do PDF corretos.
- [ ] Rodapé do volume certo (não “Do Prompt ao Copiloto” no volume de Generative
      Models).
- [ ] Sumário clicável; links internos funcionam.
- [ ] Arquivo final no diretório combinado, com nome estável.
- [ ] Uma cópia do HTML/fonte de build preservada para regerar.

## Verificação automática

`scripts/check_guide.py` verifica:

- tamanho A4, número de páginas, páginas vazias/quase vazias;
- entradas do sumário fora do intervalo;
- título do bookmark ausente na página indicada (o erro clássico de sumário);
- metadados vazios;
- proporção de páginas com pouco conteúdo.

Ele não julga beleza nem conteúdo; isso é leitura humana.

## O que a experiência deixou

Dois defeitos reais que este checklist evita:

1. **Sumário contaminado.** “Quem faz o quê” apareceu no capítulo 0 e o sumário apontou
   para a página 6 em vez da 19. A correção foi buscar pelo kicker/número.
2. **Tabela longa começando na página seguinte.** O apêndice A tinha uma tabela de 80
   linhas com `break-inside: avoid`; a página do título ficou vazia. A correção foi
   permitir quebra com `thead` repetido.
