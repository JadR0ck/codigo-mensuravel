# Portabilidade

A skill foi escrita para este harness, mas o **conteúdo** é agnóstico de modelo e
provedor. Este arquivo explica o que é portátil, o que é específico e como instalar em
outros agentes.

## O que é portátil

| Parte | Portátil? | Observação |
| --- | --- | --- |
| princípios, fichas, tags de evidência | ✅ | texto puro, qualquer modelo entende |
| `scripts/check_structure.py` | ✅ | Python 3.9+, só stdlib |
| `scripts/check_evidence.py` | ✅ | Python 3.9+, só stdlib |
| `scripts/check_guide.py` | 🟡 | precisa de PyMuPDF (`pip install pymupdf`) |
| `assets/template.py` / `.ipynb` | ✅ | Python; o notebook abre em Jupyter/Colab |
| `references/` | ✅ | Markdown; leitura sob demanda |
| `SKILL.md` | 🟡 | frontmatter `name/description` é o formato de skill deste host |
| exemplos (AutoProtege, FlashBank, Qwen, CLIP) | 🟡 | são casos didáticos, não dependências |

A skill **não chama API**, não usa rede e não exige chave. Quem chama API é o código que o
agente constrói a partir dela.

## Instalação por host

### Claude Code / OpenCode / Cowork

```bash
cp -R codigo-mensuravel ~/.claude/skills/
```

O host lê o `description` do `SKILL.md` e aciona a skill. Mantenha a pasta inteira.

### Claude.ai (sem filesystem)

- Use `PROMPT.md` como projeto/instrução personalizada.
- Anexe `SKILL.md` ou `references/` como arquivos do projeto, se o plano permitir.
- Para pacote `.skill`, use o empacotador do skill-creator.

### Cursor / Windsurf

1. Copie `PROMPT.md` para a regra do projeto:
   - Cursor: `.cursor/rules/codigo-mensuravel.mdc`
   - Windsurf: arquivo de regras do workspace
2. Mantenha `references/` e `scripts/` no repositório.
3. Na regra, diga: “leia `references/<arquivo>.md` quando o pedido for de …”.

### GitHub Copilot

Copie `PROMPT.md` para `.github/copilot-instructions.md` e mantenha o restante em
`docs/skills/codigo-mensuravel/`. O Copilot não executa os scripts; use-os no terminal.

### Agente customizado

- `PROMPT.md` como system/developer prompt.
- `SKILL.md` e `references/` como documentos expostos por uma ferramenta de leitura.
- `scripts/` expostos por shell.
- Roteamento: implemente você o “quando usar” (o host não indexa skills).

### Uso humano

`README.md`, `references/checklists.md` e `assets/decision-log.md` funcionam como manual,
sem agente.

## Como manter portátil

- **Não amarre a skill a um modelo.** “Use o modelo que passar no seu conjunto”, não “use
  GPT-4.1”.
- **Não amarre a um framework.** LangChain, CrewAI e diffusers são exemplos; o princípio
  é contrato + régua + custo.
- **Não amarre a um preço.** Preço é hipótese datada; registre a data.
- **Não amarre a um caminho absoluto.** Os scripts aceitam caminho relativo; os exemplos
  citam PDFs da disciplina, mas são opcionais.
- **Mantenha o `PROMPT.md` curto.** Ele é a versão para contexto pequeno; o detalhe fica
  nas referências.
- **Traduza se o time não lê português.** O código e os identificadores já estão em
  inglês; o texto pode ser traduzido sem mudar a estrutura.

## Dependências

```bash
# obrigatório para os scripts de estrutura/evidência
python3 --version        # 3.9+

# opcional, só para check_guide.py
pip install pymupdf

# opcional, para rodar notebooks de exemplo
pip install pandas scikit-learn transformers sentence-transformers anthropic
```

A skill em si não precisa de nenhum desses pacotes; só os notebooks que você construir.

## Segurança

- Os scripts leem arquivos locais e não fazem upload.
- `check_guide.py` abre PDFs; trate PDFs de origem desconhecida como não confiáveis e rode
  em ambiente isolado.
- A skill não contém credenciais; chaves ficam no ambiente/cofre do projeto.
- Ao adaptar para outro domínio, remova nomes e números do curso; mantenha o método.

## O que continua específico do curso

- `references/exemplars.md` aponta para os dois PDFs da disciplina.
- Os playbooks usam casos de AutoProtege, FlashBank, Contábil Norte, Qwen3 e CLIP.
- Os thresholds (89/90, 10/12, 8 GiB) são do caso e valem como critério de exemplo
(`[critério]`); troque pelos do seu negócio.

Nada disso impede o uso fora do curso: são exemplos, não dependências.
