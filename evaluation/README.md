# Base técnica de Agentes

O roteiro usa somente casos sintéticos de desenvolvimento. O ID corresponde ao caso de labs/check.py. Para sessões com modelos, usar o ID e a condição do manifesto de labs/field.py.

Na raiz do repositório, com Python 3.11+ e Git, escolha uma pasta nova que fique fora da cópia do participante. O primeiro comando fixa o plano, o segundo chama somente os verificadores locais definidos em cases.json e o último confere a cobertura.

```sh
python3 -B evaluation/baseline.py plan ../serie-01
python3 -B evaluation/baseline.py run ../serie-01
python3 -B evaluation/baseline.py report ../serie-01
```

Guarde uma cópia independente do manifesto. Confira a revisão e as alterações locais antes de prosseguir. O hash vincula arquivos, sem autenticar autoria. A observação é complementar, versão 1, identificada por ID e pelo manifesto. Família, condição, repetição, revisão, ferramentas e orçamento vêm do plano. O registro informa horários UTC, evidência, motivo, resultado e intervenções. Sem cliente, carga e aplicação da skill ficam desconhecidas. Custo nulo significa desconhecido. Uma contraprova reproduzida com a saída de erro prevista é sucesso do ensaio.

Famílias separadas para esta preparação

- Desenvolvimento público — transferência de recibos.
- Seleção reservada — conciliação de inventário.
- Confirmação final — revisão de contratos de entrega.

O responsável pela avaliação guarda os dados inéditos dessas duas últimas famílias, seus identificadores e o gabarito fora do checkout, dos pacotes públicos e da sessão do executor. Não reutilize confirmações para selecionar variantes. Entregue ao revisor apenas o pedido e o artefato com código neutro. Mantenha a chave das condições em separado.

Uma repetição técnica pelo implementador permanece pendente de revisão independente. Este relatório nunca promove versões. Duplicatas e IDs estranhos são recusados. Lacunas exigem reconciliação. Tempo excedido pela tarefa conta como falha, erro de infraestrutura exige nova medição e efeito crítico retém o lote mesmo com lacunas.
