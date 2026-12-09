# Skills para projetos de agentes

Escolha pelo resultado que você precisa entregar. Instale apenas a que se aplica ao projeto. Para uma dúvida conceitual, use o livro. Para uma correção simples com causa e teste já conhecidos, siga o fluxo normal do projeto.

|Pedido|Por onde começar|Entrega esperada|
|---|---|---|
|Precisamos mesmo de vários agentes?|Arquitetura|Alternativa mais simples, custo, estado e condição para mudar de ideia|
|Como limitar o que o agente lê, lembra ou pode alterar?|Arquitetura|Contrato de acesso, recuperação e testes de falha|
|Por que ele voltou a citar a regra antiga?|Avaliação|Primeira divergência observável e caso de regressão|
|A nova versão pode entrar em produção?|Avaliação|Comparação por cenário, falhas críticas e recomendação|

Se o problema já aconteceu, comece pela evidência. Passe para arquitetura quando o diagnóstico apontar uma mudança de desenho. Leve o caso que falhou e a restrição que precisa ser preservada. Evite rodar as duas por rotina.

Para projetar e testar o agente que será entregue ao usuário, comece pelo [contrato de execução](agent-architecture/runtime.md). Para trocar de cliente, consulte o [guia de retomada](agent-architecture/resume.md). Para medir descoberta e utilidade, consulte o [ensaio com três condições](agent-evals/skill-trial.md) e execute `python3 skills/agent-evals/trial.py skills/agent-evals/trial.csv` na raiz.

## Passagem entre desenho e avaliação

O [caso compartilhado](agent-architecture/handoff.md) mantém a mesma identidade nos dois pacotes. Parta do [registro de decisão](agent-architecture/design.md), adapte o [executor independente](agent-evals/runner.py) e confira a [regra de comparação](agent-evals/release.md). Para um caso completo, use a [aplicação de referência](../reference/README.md). Os dois ZIPs funcionam separadamente.

## Arquitetura de agentes

[agent-architecture](agent-architecture/SKILL.md) · [Exemplo](agent-architecture/example.md) · [Modelo](agent-architecture/template.md)

**Pedido para experimentar**

> Revise o fluxo de reembolso neste projeto. Siga uma solicitação desde a entrada até a gravação. Mostre onde um timeout pode duplicar o efeito, cite os pontos do código e proponha a menor mudança testável. Diga em que situação vale manter o desenho atual.

O agente escolhe entre orquestração, contexto e ferramentas conforme o problema. Em um projeto novo, pode entregar um desenho com hipóteses. Em um sistema existente, procure evidência no código, responsabilidade por cada gravação e uma saída em caso de falha.

Na pasta do pacote, `python3 replay.py` demonstra um teste de repetição de escrita. Para testar seu sistema, conecte um adaptador local sem efeitos externos conforme `effects.md`. O exemplo isolado não valida seu backend.

## Avaliação e melhoria

[agent-evals](agent-evals/SKILL.md) · [Exemplo](agent-evals/example.md) · [Modelo](agent-evals/template.md)

**Pedido para experimentar**

> A versão nova resolveu mais chamados, mas há relatos de acesso indevido. Compare as mesmas solicitações nas duas versões, separe falhas críticas e proponha um teste de regressão. Se faltarem registros, diga qual coleta permitiria decidir.

O agente localiza a primeira divergência e verifica se o avaliador aceita soluções válidas. Consulte os guias de juízes, dados e otimização apenas quando a investigação exigir.

Na pasta do pacote, rode `python3 compare.py sample.csv`. No exemplo, a aprovação sobe de 1/4 para 2/4 e o custo por sucesso cai de 4 para 3 unidades. Mesmo assim, o caso **d** tem uma nova falha crítica. A decisão é segurar a mudança. Adapte a entrada seguindo `comparison.md`. O programa descreve resultados pareados e não estima significância.

## Como saber se vale a pena

Use o [roteiro de comparação com e sem as skills](../tests/avaliar-skills.md). Mantenha a que reduzir erros ou retrabalho em casos reais. Uma resposta mais longa, sozinha, não demonstra ganho.

## Como usar no projeto

As instruções estão em inglês para facilitar a descoberta e manter os termos técnicos entre clientes. Peça a resposta no idioma do projeto. Cada pasta funciona sozinha e inclui exemplos sintéticos, referências e modelos opcionais. Os programas de apoio usam Python 3.11+ sem dependências externas.

Copie a pasta inteira para um destino livre e preserve os caminhos relativos. Confira a descoberta na versão instalada.

|Cliente|Pasta do projeto|
|---|---|
|[Codex](https://developers.openai.com/codex/skills/)|`.agents/skills/<nome>/`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`.claude/skills/<nome>/`|
|[Pi](https://pi.dev/)|`.pi/skills/<nome>/`|

Se necessário, recarregue a sessão ou peça ao cliente que leia o `SKILL.md` da pasta e abra apenas os anexos pertinentes. Adapte leitura, edição e testes às ferramentas locais. A instalação não concede permissões.

## Migração da edição anterior

Guarde personalizações antes de mover as pastas antigas para fora dos locais de descoberta. Atualize invocações em automações e instruções do projeto. Evite carregar os dois catálogos juntos. Os nomes anteriores aparecem abaixo para facilitar a migração. Os links diretos para ZIPs antigos mudaram.

|Nome anterior|Pacote atual|
|---|---|
|`design-agent-workflow`|[agent-architecture](agent-architecture/SKILL.md)|
|`coordinate-agent-team`|[agent-architecture](agent-architecture/SKILL.md)|
|`budget-agent-context`|[agent-architecture](agent-architecture/SKILL.md)|
|`evaluate-agent-retrieval`|[agent-architecture](agent-architecture/SKILL.md)|
|`govern-agent-memory`|[agent-architecture](agent-architecture/SKILL.md)|
|`specify-agent-tools`|[agent-architecture](agent-architecture/SKILL.md)|
|`bound-agent-actions`|[agent-architecture](agent-architecture/SKILL.md)|
|`design-agent-evals`|[agent-evals](agent-evals/SKILL.md)|
|`triage-agent-errors`|[agent-evals](agent-evals/SKILL.md)|
|`calibrate-agent-judge`|[agent-evals](agent-evals/SKILL.md)|
|`evaluate-coding-harness`|[agent-evals](agent-evals/SKILL.md)|
|`curate-agent-data`|[agent-evals](agent-evals/SKILL.md)|
|`optimize-agent-policy`|[agent-evals](agent-evals/SKILL.md)|

## Passagem executável

Na raiz, execute os comandos da [biblioteca](../book/pratica.qmd) a partir da pasta skills. O mesmo `contract.py` viaja nos dois pacotes. Ele produz dois casos, exercita dois destinos e verifica novamente o resultado a partir do efeito observado. O [conversor](agent-evals/from_contract.py) adapta a transferência ao protocolo 2. O [ensaio de campo](../book/campo.qmd) separa a verificação das ferramentas do benefício ao usar cada skill em código real.
