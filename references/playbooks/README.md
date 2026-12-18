# Playbooks por domínio

Leia só o que o pedido exige. Cada playbook tem decisões típicas, métricas, armadilhas e um
critério de saída.

| Arquivo | Quando ler |
| --- | --- |
| `representacao.md` | classificação/recuperação clássica, BoW/TF-IDF/embeddings/atenção |
| `classificacao-generativa.md` | taxonomia fechada com LLM/SLM, JSON, prompt ladder, validação |
| `agentes.md` | function calling, loop/roteador, `allowed`, negação/fallback, retries, custo/limites, memória 30d, lacunas/`source`, HITL |
| `fine-tuning.md` | QLoRA, extração, tom, regressão, decisão de produção |
| `multimodal.md` | leitura de imagem, tokens visuais, difusão, evidência visual (M1/M2), prompt injection em mídia, HITL |
| `compressao.md` | quantização, poda, destilação de LLM, critério de versão |

Regra comum: o playbook não substitui a régua. Ele diz **o que** medir; o conjunto de
avaliação e o critério de aceite vêm do caso.
