# codigo-mensuravel

Skill para construir, revisar, testar e documentar código de IA como um **artefato
mensurável**: baseline, avaliação separada, versões incrementais, custo, guardrails,
fichas de decisão e evidência rastreável. Nasceu dos notebooks das disciplinas de
Knowledge Management e Generative Models e serve a demos de LLM, RAG, agentes,
fine-tuning e ML clássico.

Versão atual: **v1.4** (inclui playbook de agentes em produção: function calling,
permissões com flag `allowed`, negação/fallback, retries, orçamento de tokens, passos
máximos, memória com validade de 30 dias, lacunas/`source`, prompt injection em mídia e
human-in-the-loop).

## Instalação

### Claude Code / skills locais

```bash
git clone https://github.com/<seu-usuario>/codigo-mensuravel.git \
  ~/.claude/skills/codigo-mensuravel
```

A skill passa a aparecer como `codigo-mensuravel`. Para atualizar:

```bash
cd ~/.claude/skills/codigo-mensuravel && git pull
```

Se você já tem a pasta local, copie para o diretório de skills:

```bash
cp -R codigo-mensuravel ~/.claude/skills/
```

### Outros agentes (Cursor, Copilot, Windsurf, agente próprio)

Veja `PORTABILITY.md`. O caminho curto é usar `PROMPT.md` como regra de projeto /
system prompt e manter `references/` acessível ao agente.

## Como usar

A skill tem cinco modos: **build** (criar demo/notebook com régua, baseline e placar),
**review** (auditar código com achados priorizados), **document** (virar guia/PDF
comentado), **test** (rodar notebooks e capturar evidências) e **enrich** (atualizar um
guia com novos resultados e changelog). Peça o modo pelo objetivo, por exemplo:

- *"Crie uma demo de RAG para uma seguradora, no padrão da disciplina."* → build
- *"Esse notebook mede o que promete? Revise."* → review
- *"Transforme esses notebooks num guia comentado em PDF."* → document
- *"Rode os notebooks e acrescente os resultados."* → test
- *"Atualize o guia com a nova medição."* → enrich

O template executável de guardrails para agentes está em
`assets/agent_guardrails.py`:

```bash
python3 assets/agent_guardrails.py
```

## O que ler primeiro

1. `SKILL.md` — o contrato: quando aciona, os cinco modos (build, review, document,
   test, enrich), os portões de qualidade e o fluxo.
2. `PROMPT.md` — a versão compacta, para agente com contexto curto ou sem filesystem.
3. `AGENTS.md` — a entrada genérica para quem não carrega `SKILL.md`.
4. `PORTABILITY.md` — receitas para Claude Code, Cursor, Copilot, agente customizado e uso
   humano; o que é dependência e o que é exemplo.
5. `references/blueprint.md` — a estrutura canônica de notebook/script e os templates
   de célula.
6. `references/decision-rubric.md` — como escrever uma ficha de decisão e as dez
   categorias.
7. `references/checklists.md` — o que conferir antes de entregar.
8. `references/anti-patterns.md` — os 46 erros mais comuns e o conserto.
9. `references/evidence.md` — hierarquia da evidência, etiquetas e protocolo de teste.
10. `references/metrics.md` — árvore de decisão de métrica.
11. `references/publication-qa.md` — sumário, quebras, tabelas e metadados do PDF.
12. `references/exemplars.md` — os dois guias prontos como modelo.
13. `references/playbooks/` — representação, classificação generativa, agentes em
    produção, fine-tuning, multimodal (evidência visual + prompt injection) e compressão.
14. `assets/template.py`, `assets/template.ipynb`, `assets/decision-log.md`,
    `assets/evidence-ledger.md`, `assets/agent_guardrails.py`.
15. `scripts/check_structure.py`, `scripts/check_evidence.py`, `scripts/check_guide.py`.

## Como testar o auditor

```bash
# um notebook
python3 scripts/check_structure.py caminho/para/demo.ipynb

# um diretório inteiro
python3 scripts/check_structure.py caminho/para/projeto

# saída JSON / modo estrito
python3 scripts/check_structure.py caminho/para/projeto --json
python3 scripts/check_structure.py caminho/para/projeto --strict

# etiquetas de evidência em um guia/HTML/markdown
python3 scripts/check_evidence.py caminho/para/guia.md

# QA estrutural do PDF (sumário, páginas vazias, metadados)
python3 scripts/check_guide.py caminho/para/guia.pdf
```

O script procura sinais: setup, dados, avaliação, baseline, iterações, endurecimento,
custo e fechamento; além de versões fixas, chave protegida, gabarito, schema, validação
e trace. Ele **não prova** que a avaliação é boa — só que ela existe. Use o resultado
como ponto de partida de uma revisão.

## Três prompts para experimentar

1. **build**
   > Crie uma demo de triagem de mensagens de atendimento no padrão da disciplina.
   > Preciso de baseline, placar com custo e fichas de decisão. Os dados estão em
   > `dados/atendimento.json`.

2. **review**
   > Revise este notebook contra o padrão de código mensurável. Quero os achados
   > priorizados e um plano de correção, sem reescrever o código.

3. **document**
   > Transforme estes três notebooks num guia comentado. Use os resultados que estão
   > salvos; onde não houver medição, marque como não medido. Não invente números.

## Novidades da v1.4

- **Playbook de agentes reescrito** (`references/playbooks/agentes.md`): function calling
  (função Python com travas, `@tool`, validação pré-execução, OpenAI/Anthropic,
  `tool_calls`/`tool_call_id`, MCP), grafo de estado com nós e roteador condicional,
  permissão por flag `allowed`, negação de acesso × erro de dado, fallback validado,
  falhas transientes com retry limitado, contagem de tokens/custo fantasma, passos
  máximos, memória curta/longa com ciclo de 30 dias, consistência/lacunas/`source`,
  prompt injection em mídia e human-in-the-loop com resolução de conflitos;
- **`references/playbooks/multimodal.md` expandido**: LMM × CV/OCR, evidência salva antes
  do modelo com IDs M1/M2, Base64 fora do trace, threshold de nitidez, fato observável ×
  lacuna, defesas contra prompt injection em imagem, `route_proposal` e HITL;
- **novo template executável** `assets/agent_guardrails.py`: catálogo de ferramentas,
  `allowed`, validação, distinção dado × negação × transiente × permanente, retry com
  teto, orçamento, custo fantasma, fallback e trace;
- **14 anti-padrões novos (33–46)**: autonomia sem trilhos, permissão da LLM, retry em
  negação, fallback silencioso, orçamento no prompt/`recursion_limit`, custo fantasma,
  memória eterna, permissão depois do contexto, lacuna suavizada, fonte fabricada,
  injection em mídia, autoconfiança como aprovação, mídia sem prova, conflito de
  políticas;
- nova categoria **Agentes** na rubrica de decisões, checklist “Build — agentes,
  ferramentas e trilhos”, checklist “Review — agentes e mídia” e novos portões
  (Permissão, Lacunas) no contrato de qualidade;
- `SKILL.md`, `PROMPT.md` e `AGENTS.md` atualizados com as regras que mais mudam decisão
  em produção.

## Novidades da v1.3

- novo playbook `references/playbooks/classificacao-generativa.md`: prompt ladder
  (E1..E6), Structured Outputs com `enum`, validação independente, repetições,
  calibração de SLM e critérios de custo;
- `fine-tuning.md` com os aprendizados do caso QuantumCommerce: alvo enxuto, curva de
  passos em validação, base × adaptador no mesmo prompt, `fp16`/`bf16`, `pyarrow` e
  `torchao`;
- 10 anti-padrões novos (23–32): escolher no teste, “100%” como manchete,
  `temperature=0`, JSON livre, calibração no teste, comentário fixo, `assert` de chave,
  few-shot sem custo, política diferente na seção final e baseline de formato;
- blueprint com a variante de classificação e um harness com IC95 + F1 macro + formato;
- checklists e gates de qualidade com validação fora do teste e formato separado;
- `AGENTS.md`/`PROMPT.md` com as duas regras que mais mudam decisão: validar fora do
  teste e medir JSON válido à parte.

## Novidades da v1.2

- modos **test** e **enrich** no `SKILL.md`;
- hierarquia da evidência e etiquetas (`[medido]`, `[relatado]`, `[critério]`,
  `[bancada]`, `[estimado]`, `[não medido]`);
- matriz de testabilidade e protocolo de execução;
- árvore de escolha de métrica;
- cinco playbooks por domínio;
- QA de publicação (sumário, tabelas longas, páginas vazias, metadados);
- `check_evidence.py` e `check_guide.py`;
- portabilidade: `PROMPT.md`, `AGENTS.md` e `PORTABILITY.md` para uso fora deste host.

## O que ainda falta (proposital)

- **Avaliação formal da própria skill:** ainda não há uma suíte de `evals/` (casos de
  teste com gabarito, baseline sem skill e resultados) rodada via skill-creator; a
  revisão humana dos modos continua sendo o próximo passo.
- **Otimização da descrição de acionamento:** a descrição foi ampliada na v1.4 para
  cobrir agentes em produção (function calling, `allowed`, retries, orçamento de tokens,
  memória, lacunas/`source`, prompt injection em mídia e HITL), mas ainda falta rodar o
  otimizador de gatilhos com um conjunto de queries (should-trigger × should-not-trigger).
- **`export_guide.py`:** o gerador de PDF (HTML → Chrome → PyMuPDF) continua fora da
  skill; o pipeline do guia anterior ainda não foi generalizado.
- **Licença:** o repositório ainda não tem `LICENSE`; falta escolher entre MIT, Apache
  2.0 ou outra.
- **Testes automatizados:** `assets/agent_guardrails.py` roda como demo executável, mas
  ainda não há `pytest`/CI cobrindo os scripts e o template.

## Estrutura

```
codigo-mensuravel/
├── SKILL.md
├── README.md
├── PROMPT.md
├── AGENTS.md
├── PORTABILITY.md
├── references/
│   ├── blueprint.md
│   ├── decision-rubric.md
│   ├── checklists.md
│   ├── anti-patterns.md
│   ├── evidence.md
│   ├── metrics.md
│   ├── publication-qa.md
│   ├── exemplars.md
│   └── playbooks/
├── assets/
│   ├── template.py
│   ├── template.ipynb
│   ├── decision-log.md
│   ├── evidence-ledger.md
│   └── agent_guardrails.py
└── scripts/
    ├── check_structure.py
    ├── check_evidence.py
    └── check_guide.py
```
