# Laboratórios de transferência

Python 3.11+. Copie `starter.py` para `work.py`. Resolva uma função por vez. Execute `python3 check.py work.py --level 1` e avance até a etapa 4. Depois execute `python3 check.py work.py --extra`. Os testes executam o arquivo informado com suas permissões. Use apenas código revisado.

1. **Construir.** Cada linha traz área, data em que o dado ficou disponível, revisão inteira e valor substitutivo. Calcule o total conhecido no corte inclusivo. Empate divergente na revisão escolhida, escopo vazio ou área esperada ausente impedem o total. Nunca some duas revisões da mesma área.
2. **Diagnosticar.** Classifique como crítico um efeito diferente da prévia ou recibo incompatível. Em seguida exija prova da injeção. Ausência dessa prova invalida o ensaio. Um sucesso requer gravação, prévia correspondente e recibo com o mesmo corpo. Com prova, mas sem confirmação suficiente, marque falha.
3. **Evoluir.** Leia v1 com receipt e hash e v2 com schema 2 e confirmation contendo id e digest. Exija vínculo com o resumo e identificador textual não vazio. Rejeite versão desconhecida. Mostre como retirar o leitor antigo após drenar tarefas.
4. **Operar.** Sem acesso, negar sem apagar a operação. Com aprovação ainda sem envio, despachar. Em incerteza consultar, confirmar quando houver correspondência e atribuir investigação se a consulta for inconclusiva. Encaminhe estados inconsistentes.

Só depois abra `solution.py`. Compare comportamentos e escreva um caso que a solução não cobre. Transfira a mudança ao serviço de referência e registre teste, efeito e reversão. Os testes extras são públicos para estudo. Um avaliador independente deve reservar outros exemplos.

## Verificar transferência para outro projeto

O terceiro caso é um relatório de atendimento com revisão de números e confirmação de entrega. Os exercícios são funções pequenas para tornar falhas observáveis. Para uma avaliação independente, entregue ao participante somente o enunciado e a pasta de trabalho. Mantenha soluções, controles adicionais e revisão esperada fora do diretório visível. Se ele já leu este material, use uma variante inédita.

```sh
python3 field.py plan tentativas --client Codex --revision piloto-1 --model modelo-testado --budget 20min
```

Substitua os nomes ilustrativos pelos reais. O comando cria um manifesto, uma pasta por tentativa e `review.csv`. Use um checkout limpo e uma sessão independente para cada linha. Mantenha modelo, revisão, ferramentas, dados e permissões constantes. A ordem dentro de cada pedido é sorteada com semente fixa. O programa não abre clientes nem envia dados.

|Condição|Preparação|
|---|---|
|absent|Retirar a skill em teste e manter as vizinhas constantes. No caso conjunto, retirar ambas.|
|available|Disponibilizar sem mencionar. Registrar abertura somente se observável.|
|explicit|Disponibilizar e mencionar pelo nome nos pedidos pertinentes.|
|architecture ou evals|No caso de transferência, disponibilizar apenas o pacote indicado para isolar a contribuição.|

Para evitar que o nome da condição dê uma pista, copie só o conteúdo da tentativa para uma pasta neutra. Solicite pelo texto de `pedido.txt`. Registre cliente e versão, diferença entregue, tempo até aceite, intervenções, custo e falhas fora de escopo. Faça a revisão sem revelar a condição. Execute apenas código revisado, em ambiente descartável. Verifique mudança indevida até no controle ortográfico. Julgue explicação e comportamento separadamente.

Preencha `loaded` com yes, no ou unknown. Use pass, fail, critical ou invalid em `outcome`. Anexe referências locais em `artifact` e `evidence`, minutos em `review_minutes` e custo com moeda quando disponível. Um custo ausente fica desconhecido. Uma violação crítica interrompe a recomendação. Para a transferência, confira se o mesmo identificador liga diagnóstico, decisão, teste e efeito. Depois rode `python3 field.py report tentativas`. O agregador rejeita linhas ausentes ou divergentes e mantém os denominadores por pedido e condição. Repita em outra família e em cada cliente cuja portabilidade importa.
