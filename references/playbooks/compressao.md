# Playbook — compressão de modelos

## Quando usar

Quando o modelo não cabe na GPU, a latência está alta ou o custo por documento precisa
cair. Compressão é troca: memória, velocidade e qualidade se movem em direções diferentes.

## Decisões típicas

1. **Comparar a mesma arquitetura em precisões diferentes.** fp16, int8, NF4; incluir um
   modelo menor em fp16 para contrastar “menos bits” × “menos parâmetros”.
2. **Medir memória, TTFT e tokens/s separadamente.** Menos bytes não garantem mais
   velocidade; o kernel pode converter os pesos na multiplicação.
3. **Aquecer e sincronizar a GPU.** O primeiro passo inclui preparação de kernels; sem
   `synchronize`, o relógio mede o enfileiramento.
4. **Medir qualidade na tarefa, não só PPL.** A PPL pode subir 4% enquanto os campos caem
   53 pontos.
5. **Poda pela influência de bloco.** Remover as camadas que menos alteram a representação;
   renumerar `layer_idx` e ajustar `num_hidden_layers`.
6. **Destilação com o mesmo tokenizador.** A KL compara posição a posição; vocabulários
   diferentes invalidam a comparação.
7. **Temperatura na destilação.** `T > 1` expõe alternativas; o fator `T²` compensa o
   gradiente.
8. **Critério antes do número.** Perda máxima, memória máxima, vazão mínima e custo
   máximo. Se o critério mudar depois da tabela, registre.
9. **Reavaliar respostas guardadas.** O resumo pré-calculado pode usar uma regra antiga;
   reavalie com a função do código.

## Métricas

| Pergunta | Métrica |
| --- | --- |
| cabe na GPU? | GiB dos pesos e pico de geração |
| ficou mais rápido? | TTFT + tokens/s |
| perdeu qualidade? | campos corretos + tarefa aceita + JSON válido |
| a perplexidade antecipa? | PPL vs campos (comparar) |
| a poda compensa? | memória/tokens/s vs campos |
| o aluno aprende? | KL, mesmo topo, CE, perda de Hinton |
| atende ao critério? | perda ≤ limite, memória ≤ limite, vazão ≥ mínimo |

## Armadilhas

- **8 bits mais lento que 16.** O bitsandbytes converte na multiplicação; a economia de
  memória não vira velocidade.
- **PPL como decisão.** Ela mede a referência token a token, não a geração livre.
- **Kernel ausente.** Sem kernel quantizado, a compressão só economiza memória.
- **Critério incompleto.** Sem vazão, o int8 pode “vencer” sendo 3,5× mais lento.
- **Resumo velho.** Reavalie as respostas guardadas; a regra de normalização pode ter
  mudado.
- **Poda sem retreino.** O modelo não tem chance de se adaptar; a queda pode ser abrupta.

## Critério de saída

- [ ] Memória, TTFT, tokens/s e qualidade na mesma tabela.
- [ ] Tarefa aceita, não só PPL.
- [ ] Critério escrito antes da tabela.
- [ ] Mudança de critério registrada.
- [ ] Reavaliação do artefato, não do resumo.
- [ ] Custo por documento/mês quando for produção.
