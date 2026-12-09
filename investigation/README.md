# Investiga

Laboratório de arquitetura para investigação de indicadores. A CLI usa uma pergunta em português, fontes sintéticas versionadas e uma política substituível. O contrato cobre inscrições de abril de 2026 e duas datas explícitas. Uma pergunta incompleta pede esclarecimento. Reenvie a pergunta corrigida. O exemplo não é um interpretador geral de linguagem natural.

## Executar a investigação

Entre em `investigation`. Use Python 3.11+ com base de fusos disponível. O núcleo usa a biblioteca padrão. Comece com dados fictícios e rode os comandos em uma pasta gravável.

```sh
python3 -m investiga demo
python3 -m investiga demo --budget 1
python3 -m investiga demo --question "O que mudou nas inscrições?"
python3 -m investiga.knowledge
python3 -m investiga.benchmark evidence/confirmation --verify
```

No primeiro pedido, compare 17 em 5 de maio com 21 em 10 de maio. Os dois números descrevem abril. A retificação de Norte passou de 10 para 14 e Sul permaneceu em 7. A tentativa que sofreu timeout foi descartada. A mudança observada é compatível com a revisão da fonte. O relatório cita as linhas e preserva a limitação causal. O segundo comando deve parar pelo orçamento. O terceiro pede os dois cortes.

## Salvar uma recomendação com supervisão

Em um primeiro terminal, inicialize uma pasta nova e mantenha o serviço local em execução. Ele escuta somente em 127.0.0.1. O parâmetro de falha é exclusivo do laboratório.

```sh
python3 -m investiga init sandbox
python3 -m investiga.service sandbox --lab-faults
```

Em outro terminal, na mesma pasta `investigation`, faça uma leitura restrita e depois prepare a recomendação autorizada.

```sh
python3 -m investiga --key sandbox/sul.key prepare limitado
python3 -m investiga --key sandbox/ana.key prepare caso-01
```

Confira ação, projeto, evidências, conteúdo e validade. O serviço reconstrói a prévia canônica com a versão autorizada. Para corrigir uma intenção, cancele a anterior com `cancel caso-01` e prepare outra chave. Para aprovar a prévia lida, copie o valor de `hash`. A validade é de 15 minutos.

```sh
printf 'Resumo da prévia conferida: '
read -r h
python3 -m investiga --key sandbox/ana.key approve caso-01 "$h"
python3 -m investiga --key sandbox/worker.key work caso-01 "$h" --lose
python3 -m investiga pending
python3 -m investiga --key sandbox/worker.key work caso-01 "$h"
python3 -m investiga --key sandbox/operator.key metrics
python3 -m investiga export caso-01
```

O primeiro trabalhador perde a conexão depois do efeito e registra investigação. O segundo processo só consulta o recibo pela chave. Confira uma gravação e nenhum envio adicional. Encerre o serviço com Ctrl+C. O comando `python3 -m investiga.drill` executa uma versão automatizada e isolada do incidente.

As chaves locais são segredos descartáveis. Não as inclua em commits. No laboratório, a mesma conta do sistema operacional pode abrir todos os arquivos. Para uso compartilhado, isole identidades e processos, use transporte autenticado e protegido, rotacione credenciais, restrinja a leitura dos bancos e retire a injeção de falhas. A única escrita de negócio deste exercício salva uma recomendação. O agente não reexecuta jobs.

## Mapa do código

- `data.py` contém cortes de disponibilidade, contrato da pergunta e ferramentas autorizadas.
- `planner.py` decide leituras, limita custo, confere a evidência e monta afirmações.
- `knowledge.py` compara recuperação, cache e retomada por revisão em laboratório separado.
- `service.py` mantém a autoridade de aprovação e o destino. `client.py` implementa o trabalhador, o leitor compatível e exportação OTLP/JSON.
- `benchmark.py` fixa tarefas e confere efeitos analíticos. `drill.py` sobe o serviço em outro processo, disputa uma escrita e restaura uma cópia.
- `integrations.py` contém o ensaio opcional com MLflow local e a consulta explícita de metadados de um job do Databricks. Nenhum perfil é escolhido automaticamente.

## Verificar e comparar

```sh
python3 -m unittest discover -s tests -v
python3 -m investiga.drill
python3 -m investiga.benchmark novo-ensaio --split development
```

Os testes abrem portas efêmeras locais. Para testar também políticas com modelo, configure um servidor compatível com respostas estruturadas em loopback, `MODEL_PORT`, `LOCAL_MODEL` e `MODEL_SHA256`. Use `python3 -m investiga.benchmark outro-ensaio --split confirmation --models`. A referência usou Qwen2.5 0.5B Instruct GGUF Q4_K_M, llama.cpp do LM Studio 2.83.0 em CPU, contexto 4096, temperatura zero. Os arquivos preservados em `evidence` permitem conferir resultados sem pesos. Os conjuntos são públicos, sintéticos e não servem como validação cega futura.

O modo `adaptive` usa regras. `model` escolhe uma leitura por turno. `team` consulta dois especialistas consultivos em sequência depois de leituras paralelas, com veto por revisão. `fixed` e `parallel` leem todas as fontes autorizadas. Um orçamento inclui leituras e chamadas. O prazo é conferido entre operações e após o retorno. Para interrupção rígida de I/O use supervisão externa. O trabalhador conserva o estado do envio. Uma investigação interrompida antes da prévia pode ser recalculada.

## Extensões opcionais

`python3 -m investiga.knowledge --lsa` requer scikit-learn. `python3 -m investiga.integrations trace-local pasta-nova` requer MLflow, testado com 3.17.2 em Python 3.12. O destino é SQLite local e o comando relê o rastro. `python3 -m investiga.integrations job ID --profile PERFIL` requer a CLI Databricks autenticada e faz somente leitura. Estado de execução isolado não demonstra publicação. Nenhum dado desse comando é enviado ao modelo.

A demonstração de aprovação é restrita ao projeto A. Bia permite exercitar a fronteira de leitura do projeto B. Troque a pasta de serviço e o caminho global `--queue` juntos entre ambientes para não misturar chaves de operações. Guarde o banco do trabalhador separado da autoridade do destino.

## Encerramento e revisões

Depois de uma perda, repita `work` para consultar. Se a investigação continuar, use `python3 -m investiga --key sandbox/operator.key settle ID RESUMO` com o banco correto do trabalhador. A autoridade local confirma o efeito correspondente ou bloqueia atomicamente o envio antes de declarar a ausência. O comando altera o estado da intenção. Use apenas na operação a encerrar. Para uma nova intenção, crie outra chave e obtenha consentimento.

Os manifestos dos ensaios de políticas identificam os arquivos por SHA-256. A política, os casos e o avaliador medidos foram preservados. O serviço, o cliente e a CLI evoluíram depois da coleta para endurecer a leitura de recibos e o encerramento pelo plantão. Para reconstruir esses três arquivos de transporte, aplique `patch -p1 < evidence/client-at-measurement.patch` apenas em uma cópia descartável de investigation. Verifique os hashes contra o manifesto. O laboratório de conhecimento foi acrescentado posteriormente. O ensaio de incidente usa o código atual.
