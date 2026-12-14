# Assistente de editais

Python 3.11+, biblioteca padrão, shell POSIX. Entre em `reference`. Use uma pasta gravável e dados fictícios. A CLI confia em quem controla a máquina e o SQLite. `--actor` simula identidade. Qualquer operador local pode mudar a base. O único efeito de negócio é gravar um rascunho local. A política padrão é determinística. O texto da pergunta contextualiza a proposta, e o campo estruturado campus delimita a busca.

## Edição atual

Em base antiga execute `init` antes de retomar para criar as tabelas de intenções e gerações de acesso. Guarde cópia consistente antes de migrar. Aprovações anteriores à geração precisam de nova tarefa. Recibos antigos continuam consultáveis. A CLI local pressupõe operador confiável.

Use `start --request chave` para repetir a criação com a mesma intenção. A troca de conteúdo com a mesma chave gera conflito. Revogar acesso invalida consentimentos futuros mesmo após restauração. `reconcile ID` preserva uma aprovação ainda não enviada. `metrics` lista investigações e retornos tardios. O operador local usa `resolve ID` apenas quando o destino transacional permite verificar o resultado.

A nova coleta usa contexto 4096 e evidência vinculada por tentativa. Confira `python3 verify.py evidence/current-hybrid/manifest.json evidence/current-hybrid/results.json` e repita com current-local, que retorna 1. O relatório por turno separa proposta, intervenção e efeito. Os arquivos históricos continuam disponíveis. O modo --historical sempre retorna 1 e não habilita liberação.

## Uma tarefa inteira

```sh
python3 -m editais init
id=$(python3 -m editais start | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
python3 -m editais run "$id"
python3 -m editais answer "$id" Sul
python3 -m editais run "$id"
```

Confira a prévia. Para Sul, espere 12/05, fonte s1, revisão 1 e elegibilidade pendente. Copie o valor de `token` da prévia que você leu. A aprovação vale por 15 minutos. Execute no mesmo terminal.

```sh
printf 'Token da prévia conferida: '
read -r token
python3 -m editais approve "$id" "$token"
python3 -m editais dispatch "$id" --fault after
python3 -m editais status "$id"
python3 -m editais reconcile "$id"
python3 -m editais status "$id"
python3 -m editais trace "$id"
```

A primeira consulta mostra `pending`. A segunda mostra `done` e o recibo. Cada comando abriu outro processo. Repita a reconciliação e confira que o recibo permanece igual. A opção `--fault after` simula perda da confirmação depois da gravação. Em outra tarefa, use `--fault before` e espere revisão por falta de confirmação.

## Laboratórios independentes

```sh
python3 ci.py
python3 -m editais.index
python3 -m editais.jobs
python3 -m editais.drill
python3 -m editais.evaluate ensaio-01 --repeat 2
python3 verify.py ensaio-01/manifest.json ensaio-01/results.json
```

O último comando compara regras diretas e leitura em etapas. Código 0 permite revisão humana, 1 retém a mudança e 2 sinaliza entrada malformada. A CI também provoca uma comparação incompleta e exige bloqueio. No checkout, o verificador vem da skill agent-evals. O ZIP inclui a mesma implementação.

Para isolar outro exercício, use `python3 -m editais --db outra.sqlite init` e repita o argumento global nos demais comandos. Comece com `start --campus Norte --mode loop`, copie o id e execute `run ID`. Antes da aprovação, tente `edit ID "Conferir matrícula"` e o token antigo, ou `reject ID`. Após aprovar, use `revise Norte n3 19/05` antes de `dispatch ID`. A versão antiga deve ir a revisão. `--actor bia status ID` deve falhar para uma tarefa de Ana. `access off` revoga o ator atual no simulador e `access on` restaura. Para ver opções, use `python3 -m editais --help`.

Leia store para o esquema, engine para transições, policy para modelos, mcp para consulta local, ops para manutenção e evaluate para o oráculo. O índice textual é um laboratório separado. A referência usa dados estruturados vigentes. A tabela de rascunhos simula o destino. Um serviço remoto precisa de autorização e consulta idempotente próprias. A restauração manual de permissão é apenas um controle de teste.

## Repetir a medição com modelo

Em 09/12/2026 usamos [Qwen2.5 0.5B Instruct GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67), Q4_K_M, SHA-256 `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`. O servidor local foi llama.cpp distribuído pelo LM Studio, backend 2.83.0 em CPU. Temperatura zero, limite de 128 tokens para a decisão. Pesos e servidor são opcionais e externos ao pacote. Confira a licença e o hash antes do uso.

```sh
# Terminal 1, ajuste o caminho do modelo
llama-server -m /caminho/modelo.gguf --alias qwen-0.5b --host 127.0.0.1 --port 18087 -ngl 0 -c 2048 -t 3
```

```sh
# Terminal 2, na pasta reference
export LOCAL_MODEL=qwen-0.5b MODEL_PORT=18087
python3 -m editais.evaluate ensaio-modelo --candidate local --repeat 2
python3 -m editais.team
# O verificador retorna 1 quando a mudança fica retida
python3 verify.py ensaio-modelo/manifest.json ensaio-modelo/results.json
```

Use uma pasta nova por ensaio. Pare o servidor ao terminar. Uma versão diferente do servidor, do template ou dos pesos pode mudar as decisões. Para comparar apenas o relatório já coletado, execute `python3 verify.py --historical evidence/manifest.json evidence/results.json`. O modo histórico reproduz os rótulos antigos, sempre com código 1. A primeira comparação retornou `hold`. Compare com `evidence/decision.json`. A referência acertou 18/18 e a candidata 16/18. As duas perdas ocorreram em `ambiguous`. Em `evidence/team.json`, uma decisão acertou 1/4 e a delegação 2/4, com quatro e oito chamadas respectivamente. São casos de desenvolvimento sintéticos, usados também no ajuste. Não sustentam promoção.

Outros adaptadores experimentais usam `OLLAMA_MODEL` com `--candidate ollama` no servidor local ou `swiftc -parse-as-library apple.swift -o apple-policy` e `--candidate apple` em ambiente compatível com Foundation Models. O ensaio acima cobre apenas o adaptador local.

## Corrigir a primeira divergência e medir de novo

A política `hybrid` faz uma única intervenção. Se faltou campus e existem campi distintos, o código pede esclarecimento. Nos outros turnos usa o mesmo modelo, com o mesmo prompt e contrato. No caso problemático, a chamada passa a ocorrer depois da resposta humana. Compare `route` e `result` nos eventos de decisão. O teste `test_hybrid_clarifies_without_call_then_uses_model` protege essa ordem.

|Política na mesma suíte de desenvolvimento|Aceites em 18|Chamadas ao modelo nas tentativas desse lado|Decisão|
|---|---:|---:|---|
|Regra direta|18|0|Manter como padrão|
|Qwen com opções restritas|16|18|Reter pela perda de interação|
|Clarificação em código e Qwen|18|18|Pode seguir para revisão, sem ganho demonstrado sobre a regra|

Com o servidor do exercício ativo, repita a coleta. A última linha também funciona offline e verifica o relatório incluído.

```sh
python3 -m editais.evaluate ensaio-hibrido --candidate hybrid --repeat 2
python3 verify.py ensaio-hibrido/manifest.json ensaio-hibrido/results.json
python3 verify.py --historical evidence/hybrid-manifest.json evidence/hybrid-results.json
```

O relatório `evidence/hybrid-decision.json` indica `eligible_for_review`. A correção recuperou as duas tentativas do mesmo pedido. O conjunto já era conhecido e o número de chamadas permaneceu igual. Um ensaio de confirmação precisaria de novas famílias, inclusive casos em que interpretar texto possa superar a regra.

## Laboratório de contexto em arquivos

Na pasta `reference`, execute uma rodada sem modelo ou prepare uma cópia sintética para outro leitor. Use um destino novo. Entregue ao participante apenas a pasta gerada. Peça que localize a fonte, informe a proposta e diga o que depende de aprovação. Depois compare com o percurso programado.

```sh
python3 -m editais.workspace
python3 -m editais.workspace --prepare ensaio
python3 -m editais.workspace --walk ensaio
python3 -m unittest discover -s tests -p test_workspace.py -v
```

O modo `--walk` opera sobre pastas de exercício locais de confiança. O mapa tem formato fixo. O hash detecta uma ficha alterada em relação ao índice. Só o serviço verifica validade e autoridade. O leitor não executa instruções dos arquivos.

Para repetir a inferência, use o servidor de Qwen acima com `-c 4096`, mesma porta e variáveis. Rode `python3 -m editais.workspace --local`. A saída é JSON. O código 1 indica ao menos uma tentativa sem aceite. Confira `outcome` para separar infraestrutura e erro de decisão. A gravação local em cada cenário é simulada em banco descartável. Não há publicação.

Em `evidence/workspace.json`, `run` registra pesos, backend e hashes do código. Compare os braços A (mensagem completa), B (catálogo e ficha sob demanda) e C (dois papéis com consenso em código) por caso. Em cada linha, `calls` lista propostas e bytes de texto, `walks` registra as leituras de B, `interventions` conta divergências entre a proposta final do turno e a regra, `writes` conta os rascunhos e `ms` inclui a preparação e a consulta ao destino. Os dados são sintéticos. Os nove casos e os critérios vêm de `editais.evaluate`.
