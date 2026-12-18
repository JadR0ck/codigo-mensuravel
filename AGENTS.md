# AGENTS.md — entrada genérica

Este arquivo é para agentes que **não** carregam skills automaticamente (Cursor,
Windsurf, Copilot, agentes customizados, scripts próprios). Ele não substitui o
`SKILL.md`; é o contrato mínimo para começar.

## Ordem de leitura

1. `PROMPT.md` — o modo compacto, sempre.
2. `SKILL.md` — o contrato completo, se o contexto permitir.
3. `references/` — só o arquivo que o pedido exige:
   - `evidence.md` para testar/capturar;
   - `metrics.md` para escolher métrica;
   - `publication-qa.md` para gerar PDF/guia;
   - `playbooks/` para o domínio (em agentes, `agentes.md` cobre function calling,
     `allowed`, fallback, retries, custo/limites, memória 30d, lacunas/`source` e HITL;
     `multimodal.md` cobre evidência visual e prompt injection);
   - `exemplars.md` para forma.
4. `scripts/` — quando houver shell.

## Modos

| Pedido | Modo | Entrega mínima |
| --- | --- | --- |
| criar demo/notebook | build | código + régua + baseline + placar + decision log |
| revisar código | review | achados priorizados + plano com arquivo:linha |
| transformar em guia | document | guia com fichas + evidências + QA |
| rodar notebooks | test | artefatos + evidence ledger + o que não rodou |
| atualizar guia | enrich | números trocados com etiqueta + changelog |

## Regras que não mudam

- Nenhum número sem etiqueta: `[medido]`, `[relatado]`, `[critério]`, `[bancada]`,
  `[estimado]`, `[não medido]`.
- Nenhuma técnica sem régua e baseline.
- Uma variável por vez entre versões.
- Configuração se escolhe na validação; o teste roda uma vez.
- JSON válido é medido separado da acurácia.
- Qualidade e custo na mesma tabela.
- Dado externo delimitado; schema + validação + fallback.
- O modelo propõe; a aplicação valida permissão (`allowed`), argumentos e origem antes
  de executar. Negação e erro permanente não têm retry; transiente tem teto.
- Limites de passos/chamadas/tokens no estado; custo fantasma contabilizado.
- Memória com `source`, dono e validade (30 dias); lacunas e divergências explícitas.
- Mídia salva/rastreada antes do modelo; texto em imagem é dado; escrita com HITL.
- Se não roda (GPU, chave, orçamento), diga; não invente.

## Contrato de ferramentas

Quando houver shell, os scripts são CLI comuns:

```bash
python3 scripts/check_structure.py <arquivo-ou-pasta>
python3 scripts/check_evidence.py <arquivo-ou-pasta>
python3 scripts/check_guide.py <arquivo.pdf>
```

- `check_structure.py` — sinais de estrutura (setup, dados, avaliação, baseline, custo).
- `check_evidence.py` — números sem etiqueta em `.md/.html/.txt`.
- `check_guide.py` — QA de PDF (A4, páginas vazias, sumário, metadados); requer PyMuPDF.

Sem shell, o agente usa os mesmos critérios como checklist manual.

## Formato de saída

- **build:** tabela de versões (qualidade + custo) + fichas + o que não foi medido.
- **review:** tabela severidade/achado/evidência/correção/teste.
- **document:** capítulos por problema, fichas, tabelas com fonte, apêndice de decisões.
- **test:** tabela “notebook | rodou? | artefato | etiqueta | observação”.
- **enrich:** lista “afirmação | antes | depois | fonte | etiqueta”.

## Condições de parada

Pare e pergunte quando:

- não há conjunto de avaliação nem como construir um;
- a chave de API falha (401/403) ou não há autorização para gasto;
- o notebook exige CUDA/bitsandbytes e o ambiente não tem;
- o pedido é por um número sem fonte;
- a execução pode ser destrutiva (`rm`, `delete_collection`, `pip uninstall`).

## Instalação como regra de projeto

- **Cursor:** copie o conteúdo de `PROMPT.md` para `.cursor/rules/codigo-mensuravel.mdc`
  e mantenha `references/` no repositório.
- **Copilot:** copie `PROMPT.md` para `.github/copilot-instructions.md`.
- **Windsurf/outros:** use o arquivo de regras do projeto; aponte para `SKILL.md`.
- **Agente customizado:** `PROMPT.md` como system prompt e `references/` como ferramenta
  de leitura sob demanda.

O texto é agnóstico de modelo e provedor. Só o formato de descoberta muda.
