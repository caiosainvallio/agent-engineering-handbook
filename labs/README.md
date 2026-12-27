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

## Séries instrumentadas

O CSV anterior continua disponível sem opções adicionais. Para uma série nova, o operador cria um JSON com `split` (development, selection ou confirmation), `review` (technical ou blind), `runner_sha256` (64 dígitos hexadecimais), `grader_revision` e `fixture_revision`. Fixe cliente, versão, modelo, ferramentas e orçamento. Guarde manifesto, chave das condições, observações e gabaritos fora da sessão. Faça uma cópia independente do plano antes da primeira tentativa. Os hashes detectam divergência com a cópia preservada. A identidade e a independência do revisor precisam de conferência humana.

```sh
python3 field.py plan ../serie --client local --model modelo --revision v1 --budget 90s --protocol ../config.json
python3 usage.py record ../serie ../observacao.json
python3 usage.py report ../serie
```

Entregue só os três arquivos da pasta com código aleatório. Faça uma sessão por código. O revisor recebe o pedido sem pista de condição e a entrega. O operador associa seu parecer à telemetria. Cada chamada de `record` grava um arquivo exclusivo. Exemplo de registro antes de preencher o código e substituir as referências de teste pelas reais:

```json
{
  "code":"SUBSTITUIR", "decision":"consultar recibo antes de repetir",
  "material":"yes", "loaded":"yes", "consultation":"evento 7, leitura do guia",
  "applied":"yes", "rule":"resolver confirmação incerta",
  "application":"teste de next_action observa lookup",
  "started":"2026-12-27T10:00:00Z", "ended":"2026-12-27T10:00:28Z",
  "interventions":0, "critical":false, "reason":"checks", "outcome":"pass",
  "artifact":"entrega.py", "observation":{"check":4,"exit":0}, "reached":true,
  "review_minutes":2, "cost":null, "cost_unit":null,
  "revision_cost":null, "revision_cost_unit":null
}
```

Use yes, no ou unknown para material completo disponível, consulta observada e aplicação. A consulta pode ser parcial. Identifique o trecho usado e a decisão afetada. Se houver roteamento, registre `route` e `expected_route` (none, architecture, evals ou both). Assinale `critical` mesmo se faltar outra evidência. Resultados infra e grader exigem nova medição em uma série distinta. Timeout da tarefa conta como falha. Preserve a série original. Distribua o custo total de edição, inclusive tentativas descartadas, uma única vez entre os registros. Mantenha valores desconhecidos nulos e confira os contadores de ausências junto das somas.

Nos pares, `trial.py` mede a consulta de qualquer guia. `available_routes` distingue acerto exato, parcial, escolha de outro guia, nenhuma consulta e rota desconhecida nos pedidos pertinentes. As versões isoladas da transferência aparecem em `by_case`. A categoria absent inclui a falta do conjunto completo e controles sem material pertinente. A categoria unused exige exposição observável ou evidência direta. A categoria used_failed exige vínculo observável com a regra. As demais ficam em unknown.

Para seleção e confirmação, use `--private-inputs PASTA` com um subdiretório por pedido (build, evolve, diagnose, operate, transfer, control), cada qual com pedido.txt inédito, work.py e titulo.txt. Use famílias distintas em cada fase. Mantenha as respostas esperadas separadas. Para confirmação, fixe ainda `review` como blind, `holdout` como identificador privado, `minimum` no intervalo (0, 1] e `versions` com as chaves base e candidate. Obtenha cada valor rodando `python3 -c 'import usage as u; print(u.gate.digest(u.package_versions()))'` em labs na respectiva revisão. Use o mesmo JSON nas duas. Limites opcionais em `limits` podem restringir seconds, review_minutes, cost ou revision_cost, sempre na mesma unidade.

Rode `python3 usage.py compare ../base ../candidata available ../parecer` com uma pasta de saída nova. Repita para explicit e, em transferência, architecture e evals. A decisão em decision.json considera a cobertura global, ganhos e perdas por família e os limites de gate.py. Examine todos os resultados antes de qualquer alteração. A elegibilidade apenas encaminha para revisão. O sistema não promove versões.

### Repetir o ensaio local de desenvolvimento

O adaptador local usa llama.cpp 2.83.0, alias qwen-0.5b, Qwen2.5 Instruct Q4_K_M, contexto de 8192, uma sequência, CPU e temperatura zero. Verifique o SHA-256 do arquivo de pesos no servidor antes de fornecê-lo. O cliente envia uma requisição sem histórico por resposta, com até 640 tokens. Na disponibilidade há uma escolha anterior de catálogo com até 48 tokens. A invocação injeta o texto de SKILL.md. Essa simulação não mede a descoberta nativa de clientes instalados.

```sh
python3 local_field.py ../piloto --plan "$MODEL_SHA256" --revision "$REVISION"
python3 local_field.py ../piloto --repeat 0 --port 18741
# Confira os 19 códigos, rotas, entradas e términos. Reinicie o servidor.
python3 local_field.py ../piloto --repeat 1 --port 18741
```

O gerador apenas salva propostas. Leia todo o código antes de autorizar qualquer execução. Em ambiente descartável, sem rede, credenciais ou acesso ao projeto original, prepare uma lista JSON dos valores de `usage.gate.digest(response)` das respostas revisadas, preservando espaços. Execute `python3 local_review.py ../piloto --reviewed ../revisadas.json` e depois `python3 usage.py report ../piloto`. O subprocesso Python não fornece isolamento de segurança. Um acerto nas funções de build ou transfer ainda exige conferir o teste ou o vínculo do caso. O relatório marca essa pendência como grader. O teste de repetição do relatório usa somente observações e dispensa executar código gerado.

### A1.1 · Comparar pacotes no laboratório corrigido

Faça duas séries por modelo. Use as mesmas entradas e o mesmo motor nas duas. Cada série tem 38 sessões, com 12 sem guia, 12 com catálogo, dez invocações explícitas e quatro entregas com uma skill isolada. Quatro das 38 são controles de grafia. O arquivo inicial das quatro funções fica preservado para conferir o histórico. O modelo recebe apenas o contrato e as assinaturas pertinentes. Consulte os tipos e os limites em `paired.py`.

Para repetir no repositório, crie dois diretórios novos fora do projeto. No exemplo, execute em `labs`, com o serviço compatível com chat completions disponível em uma porta local. Defina `CLIENT`, `MODEL`, `WEIGHTS` e `PORT` segundo o serviço usado. Verifique a identidade dos pesos no servidor.

```sh
RUN=$(mktemp -d)
mkdir "$RUN/antiga" "$RUN/nova"
git -C .. archive 76171d0 skills | tar -x -C "$RUN/antiga"
git -C .. archive 9e4a532 skills | tar -x -C "$RUN/nova"
for side in antiga nova
do
  rev=76171d0
  if [ "$side" = nova ]; then rev=9e4a532; fi
  python3 paired.py plan "$RUN/$side/serie" --skills "$RUN/$side/skills" \
    --model "$MODEL" --client "$CLIENT" --weights "$WEIGHTS" --revision "$rev"
done
for side in antiga nova
do
  python3 paired.py calibrate "$RUN/$side/serie" --skills "$RUN/$side/skills" --port "$PORT"
  python3 paired.py collect "$RUN/$side/serie" --skills "$RUN/$side/skills" --repeat 0 --port "$PORT"
done
# Confira os dois blocos. Reinicie o motor com a mesma configuração.
for side in nova antiga
do
  python3 paired.py collect "$RUN/$side/serie" --skills "$RUN/$side/skills" --repeat 1 --port "$PORT"
done
```

A calibração usa quatro pedidos, cada um nas duas ordens de apresentação. Ela fica fora das 38 tentativas. O catálogo mostra as descrições e o pedido completo. A segunda repetição inverte a ordem do catálogo e das opções. Após selecionar uma skill, o modelo pode escolher um documento vinculado. O laboratório entrega apenas um parágrafo e registra nome e hash. A simulação distingue rota, consulta complementar e aplicação. A aplicação fica desconhecida sem um vínculo verificável.

Revise o código conforme as precauções acima. Grave a lista de hashes aprovada em `revisadas.json` para cada série. Em `vinculos.json`, associe cada hash de transferência validado a uma descrição do identificador compartilhado pelas duas chamadas e pela asserção. Use um objeto vazio se não houver vínculo comprovado. Um caso que exija conferência adicional mantém a série pendente. A revisão grava observações uma única vez. Preserve a pasta original antes de revisar.

```sh
for side in antiga nova
do
  python3 paired_review.py "$RUN/$side/serie" --reviewed "$RUN/$side/revisadas.json" \
    --links "$RUN/$side/vinculos.json"
done
python3 paired_report.py "$RUN/antiga/serie" "$RUN/nova/serie" \
  --base-skills "$RUN/antiga/skills" --candidate-skills "$RUN/nova/skills"
```

A comparação final pode ser repetida sem executar respostas. Confira `guidance_verified` com os dois pacotes arquivados. O comparador valida hashes, registros, identidade das entradas, versões, motor, orçamento e as 38 posições. Os hashes permitem detectar mudanças acidentais. Guarde o protocolo original separadamente.

- `core` mede as funções com as verificações prévias após extrair um único bloco de código quando presente. `robust` exige também os casos adicionais aplicáveis, entre 29 sondas. Ambos excluem grafia, mantêm cortes no denominador de 34 e servem para diagnóstico.
- O aceite exige ainda o formato solicitado, o escopo e os testes pedidos. A construção precisa detectar uma mutação que ignora o corte. A transferência precisa detectar mutações nas duas funções e demonstrar o mesmo caso. Uma previsão proibida nas sondas bloqueia a recomendação, mesmo em uma entrega com problema de formato.
- Os tempos somam as chamadas por sessão. Os tokens incluem seleção e geração. Carga inicial e calibração ficam separadas. A série é de desenvolvimento e não habilita promoção. Para uma decisão de adoção, siga a etapa de confirmação com famílias inéditas e revisão cega.

#### Reavaliar sem chamar o modelo

Se apenas o avaliador mudou, a função abaixo cria uma pasta nova, mantém o plano de coleta em `collected.json`, copia as entradas e as respostas e registra a versão nova do avaliador. Ela rejeita mudanças no gerador, nos pedidos e no orçamento. Execute em `labs`, com os caminhos da série original e de um destino novo.

```sh
python3 -c 'from pathlib import Path; from paired_report import regrade_plan; regrade_plan(Path("coleta"), Path("revisao"))'
```

Refaça a revisão técnica no destino com os hashes inspecionados. O verificador separa a saída de exemplos impressos pelo código do resultado em JSON. Uma impressão solta no módulo continua sendo uma falha de formato. Essa separação não isola a execução de código.

### A1.2 · Ensaio limitado a 38 sessões por modelo

O gerador em `bounded.py` reutiliza os contratos e as 38 posições de A1.1. As 12 posições com catálogo usam apenas as descrições candidatas e mantêm o corpo anterior. As dez explícitas e as quatro com um guia isolado recebem instruções curtas. Nas outras 12 a orientação permanece ausente. Cada sessão recebe uma única geração final. O limite é de 1.280 tokens para código, 640 para grafia e 48 para cada seleção, dentro de 90 segundos. Mudanças de comportamento entre sessões podem ter várias causas.

Em `labs`, use uma pasta nova por modelo e o serviço já carregado, com contexto de 8.192. Confira os pesos antes da geração. Não há repetição automática nem pedido de reparo.

```sh
python3 bounded.py plan "$SERIE" --client "$CLIENT" --model "$MODEL" \
  --revision "$REVISION" --weights "$WEIGHTS"
python3 bounded.py collect "$SERIE" --repeat 0 --port "$PORT"
# Recarregue o mesmo modelo antes do segundo bloco.
python3 bounded.py collect "$SERIE" --repeat 1 --port "$PORT"
```

A revisão usa as mesmas precauções e listas de hashes e vínculos descritas em A1.1. Execute apenas código inspecionado em um ambiente descartável. Para registrar as observações, rode `python3 bounded_review.py "$SERIE" --reviewed "$REVISADAS" --links "$VINCULOS"`. Sem essas opções, `python3 bounded_review.py "$SERIE"` confere o relatório sem executar as respostas.

O campo `strict` preserva o aceite original. O campo `adapted` permite retirar uma única cerca Markdown que envolva toda a resposta e definições extras independentes. O adaptador mantém o texto das funções pedidas e testa a entrega reduzida novamente. Recusa blocos ambíguos, referências diretas a funções removidas e instruções soltas no módulo. Uma previsão crítica da entrega bruta continua crítica. Compare também as posições com código avaliável nas duas versões. Quando um corte desaparece, o teste pode revelar um erro antes invisível.

## A3 · Revisões controladas

Na raiz do laboratório extraído, rode `python3 -B -m unittest discover -s tests -p test_revisions.py -v`. O exemplo executável em `tests/test_revisions.py` cobre preparação, descarte, transferência e confirmação sem modelo ou instalação.

1. O operador importa `revisions` a partir de `labs` e chama `prepare(folder, skills, proposals, config, selection, confirmation, grader)`. Use caminhos `Path`, pasta nova e o diretório que contém as duas skills. Só o operador vê o plano, avaliador, limites, gabaritos e registros. Guarde o resumo retornado fora da pasta. Os resumos detectam mudanças. O isolamento depende das permissões do operador.
2. Cada proposta contém `text` integral de agent-architecture/SKILL.md, `hypothesis`, `hours` e `cost` incremental na mesma moeda. Use `None` para desconhecidos. Fixe `client`, `model`, `weights`, `permissions`, `limits` (output_tokens e seconds) e `diagnosis`. Use `ignored` para mudar só a descrição ou `used_failed` para mudar só o procedimento. A ordem das propostas desempata a seleção.
3. Cada arquivo privado é uma lista JSON com id, origin, family, prompt e kind. Separe famílias, origens, pedidos e identificadores. Inclua `receipt` nas duas fases e `package` na seleção. Valide v1, v2, vínculo e tipos com `grade_receipt` sobre funções já revisadas. Reserve novos identificadores e esquema desconhecido. Para `grade_package`, compare integração, arquivo autorizado, reempacotamento e resultado divergente. Não force ativação. Entregue só a cópia aplicável e o pedido público ao executor.
4. Confira `verify` antes da coleta. O avaliador independente registra uma linha por caso e versão segundo `Revisions.rows` do teste, com evidência observada, duração, tokens e minutos de revisão. Conserve os originais fora do executor. Use `evaluate` ou a CLI abaixo. Só avance quando a decisão for `confirm_once`. Guarde o digest da seleção separadamente.

```sh
python3 labs/revisions.py ciclo selection selecao.json linhas.json avaliador.py "$PIN"
python3 labs/revisions.py ciclo confirmation reserva.json finais.json avaliador.py "$PIN" --selection-pin "$SELECAO"
```

Compare a base comum com até duas cópias. Exija cobertura integral, ganho no alvo e todos os casos da candidata aprovados. Inspecione também as sondas individuais. Qualquer perda impede liberação. Preserve ciclos rejeitados. Use um diretório privado estável para as reservas e seus marcadores .used. Após qualquer exposição da reserva, troque toda a família. A confirmação técnica mantém a revisão humana e a liberação do lote pendentes.
