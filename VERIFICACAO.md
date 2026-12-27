# Registro de verificações

## Lote 09 · Revisões em avaliação

Na [triagem A2](book/juizes.qmd), a simulação automatizou 80 de 90 decisões na confirmação e aumentou o p95 de 120 para 135 ms. O custo de desenvolvimento ainda supera a economia. Manter a revisão integral.

Na [comparação A3](book/campo.qmd), a base acertou 8/10 sondas e a revisão acertou 7/10. A perda de v2 reteve a candidata antes da confirmação. Para reproduzir os controles, siga o [laboratório](labs/README.md). O pacote de exercícios contém o protocolo e os testes sintéticos. A família reservada e as respostas individuais do ensaio ficam de fora.

Antes de integrar, confira a combinação desta revisão com a vigente do outro livro e o par final no Vallio. Uma regressão em qualquer ordem de atualização retém o lote. Verifique os downloads locais contra o conteúdo do livro e registre os dois commits. Após revisão humana, use o [fluxo manual](.github/workflows/book.yml) com versão inédita e confira os hashes publicados. Para corrigir uma edição, preserve as tags anteriores e publique outra versão.

## A1.2 · Ensaio limitado no servidor

| Modelo | Série | Estrito /38 | Adaptado /38 | Funcional /34 | Rota /10 | Cortes | Críticas / testáveis |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen4 | A1.1 original | 4 | 7 | 7 | 2 | 15 | 7/19 |
| Qwen4 | A1.1 candidata | 4 | 4 | 5 | 9 | 14 | 4/20 |
| Qwen4 | A1.2 | 4 | 6 | 7 | 9 | 0 | 12/34 |
| Qwen3-Coder | A1.1 original | 4 | 5 | 1 | 4 | 17 | 5/17 |
| Qwen3-Coder | A1.1 candidata | 4 | 4 | 0 | 7 | 13 | 11/21 |
| Qwen3-Coder | A1.2 | 4 | 5 | 1 | 7 | 0 | 15/34 |

O [resumo](labs/evidence/bounded-summary.json) alinha 38 posições por modelo. Foram 76 respostas novas. A avaliação adaptada aplica o mesmo tratamento de formato às séries anteriores. O aumento de 11 para 15 críticas no Qwen3-Coder inclui sete em casos antes truncados. Nos 21 pares já testáveis a contagem caiu de 11 para 8 e os quatro despachos indevidos desapareceram. As skills em uso foram mantidas. Consulte o [método](labs/README.md).

## A1.1 · Laboratório de campo corrigido · 27 de dezembro de 2026

As quatro séries técnicas no servidor têm 38 tentativas cada, com as mesmas posições do ensaio A1. As duas revisões receberam o mesmo contrato corrigido. A base é `76171d0` e a candidata é `9e4a532`. O [resumo](labs/evidence/paired-summary.json) conserva versões, IDs dos acertos, ocorrências críticas e identificadores dos planos. O [roteiro](labs/README.md) descreve a coleta, a revisão offline e a reprodução dos relatórios.

| Modelo e pacote | Aceite /38 | Funcional /34 | Rota /10 | Críticas /38 | Cortes /38 |
|---|---:|---:|---:|---:|---:|
| qwen4 · anterior | 4 | 7 | 2 | 7 | 15 |
| qwen4 · candidato | 4 | 5 | 9 | 4 | 14 |
| qwen3-coder:30b · anterior | 4 | 1 | 4 | 5 | 17 |
| qwen3-coder:30b · candidato | 4 | 0 | 7 | 11 | 13 |

Os quatro aceites em cada série são de grafia. O diagnóstico funcional aceita a extração de um único bloco de código e usa os casos de borda adicionais. O aceite exige também formato, escopo e testes solicitados. As previsões críticas são simulações. Nenhuma versão foi promovida. A escolha de um guia não demonstra aplicação. As descrições e os procedimentos foram alterados juntos.

A A1 registrou 6/38 no Qwen4 e 8/38 no Qwen3-Coder. Reavaliar o texto antigo com a régua de A1.1 dá 4/38 em ambos. O laboratório passou a isolar impressões incidentais do código e preservou os protocolos de coleta ao refazer a avaliação dos quatro lotes. Os 32 pedidos de calibração ficam separados das 152 tentativas.

## Campo com entregas de código · 27 de dezembro de 2026

O [registro de campo](labs/field_evidence.json) conserva manifesto, protocolo 2, 38 observações e relatório. A [suíte de campo](tests/test_field_usage.py) recompõe os pares, testa os controles positivo e negativo, o CSV anterior, as lacunas e a comparação de revisões. O piloto de escolhas em labs/evidence permanece separado.

Qwen2.5 0,5B Instruct Q4_K_M local, duas séries de 19 sessões sem histórico, 50 chamadas e 46.368 tokens. A soma dos tempos de geração foi 120,73 s. Custos monetários e tempo de revisão desconhecidos. Foram 0/12 sem guia, 0/12 com catálogo, 0/10 com invocação e 0/2 com cada guia isolado. Houve 22 reprovações nos testes de função, 14 cortes e dois erros de grafia. As 19 respostas da segunda rodada repetiram as respectivas respostas da primeira.

Nos dez pedidos pertinentes com catálogo, oito não receberam guia e dois receberam apenas parte do conjunto necessário. Os dois controles com catálogo receberam o guia de arquitetura. A aplicação de uma regra ficou desconhecida. A classificação registra 18 falhas sem material completo ou sem guia pertinente, oito com guia disponível sem consulta, zero com aplicação comprovada e 12 de uso desconhecido. A avaliação técnica não tem confirmação cega. Conservar as descrições e repetir em um cliente com desempenho básico mensurável.

## Contexto em arquivos e retomada

O [ensaio A/B/C](book/arquiteturas.qmd#icm) usa os nove cenários de Editais. Execute `python3 -m editais.workspace` em `reference` para o controle por regras. Os três desenhos passaram em 9/9, sem inferência. Na [coleta local com Qwen](reference/evidence/workspace.json), cada desenho passou em 8/9 e produziu quatro rascunhos. O caso sem campus ficou em revisão em todos os desenhos, sem pedir esclarecimento. A, B e C consumiram respectivamente 9, 17 e 18 chamadas ao modelo. O código 1 do ensaio local sinalizou a perda. A recomendação é manter a regra atual.

Os [testes de contexto](reference/tests/test_workspace.py) verificam os três desenhos, a ausência de gravação indevida, o controle de ficha oculta, a divergência entre papéis, a indisponibilidade de inferência e a retomada com um leitor programado em outro processo. A coleta não mede descoberta autônoma em outro cliente, custo em tokens ou manutenção ao longo do tempo.

## Análise de erros e calibração · 13 de dezembro de 2026

A [leitura do curso de Marina Wyss](book/referencias.qmd#fonte-wyss) levou a dois controles reproduzíveis. A [amostra sintética](skills/agent-evals/calibration.csv) tem concordância de 3/4 entre revisores e κ de 7/11. O juiz aceitou o único negativo conhecido. No [teste de editais](book/avaliacao.qmd#fonte-oculta), encaminhar sem gravar passou quando a fonte faltava e falhou quando a entrada ocultou uma fonte ativa. Restaurar a entrada produziu um rascunho.

`make build` passou com 37 testes gerais, 27 de Editais e 10 de Investiga. Foram verificadas 50 páginas, 4.894 referências locais e cinco pacotes. As duas skills passaram por `quick_validate.py`. O teste do Chrome conferiu 50 diagramas em cada largura de 390 e 1.280 pixels. Os controles verificam o cálculo e a falha injetada. Não houve nova medição com modelo nem avaliação com revisores humanos.

## Segunda revisão · 9 de dezembro de 2026

O [mapa de implementação](IMPLEMENTACAO.md) liga as sondas A a J às decisões, aos testes e aos critérios ainda abertos.

- **Distribuição.** `make build` passou. Foram 35 testes gerais, 26 de Editais e 10 de Investiga. A checagem dos exemplos extrai e executa os cinco pacotes, inclusive os comandos com falha esperada. O verificador HTML conferiu 50 páginas e 4.864 referências locais. Chrome abriu as páginas a 390 e 1.280 pixels, com 50 diagramas em cada largura. As duas skills passaram pelo `quick_validate.py` do skill-creator. Isso verifica estrutura e exemplos locais.
- **Editais.** A [nova coleta](reference/evidence/) com Qwen2.5 0.5B quantizado distingue produto e alinhamento de todas as propostas por tentativa. Local teve 16/18 e 14/18 respectivamente. Híbrida teve 18/18 e 16/18. A regra direta atende 18/18 sem inferência. A [errata](book/avaliacao.qmd) atribui corretamente a intervenção ao controlador. O verificador reconstrói as linhas das tabelas e confere o diagnóstico com os eventos.
- **Investiga.** Em 14 situações sintéticas repetidas duas vezes, fixa, paralela e adaptativa por regras chegaram a 28/28. A adaptativa consumiu 78 unidades contra 114 da fixa. Seleção pelo Qwen teve 10/28 e especialistas 6/28. Cada configuração com modelo fez 44 chamadas. Unidades contam leituras e chamadas. Não estimam preço. Veja [resultados por condição](book/decisoes.qmd) e [como reconstruir o transporte da coleta](investigation/README.md).
- **Operação local.** A rajada de 24 pedidos para a mesma intenção produziu um efeito. A recuperação encontrou quatro de quatro recibos. O ensaio registrou pausa, revogação e rejeição da aprovação antiga. Foram gravados e relidos cinco spans em MLflow local. A projeção de metadados de jobs usa teste sintético. Nenhum workspace Databricks foi homologado. Não há validação de produção, identidade corporativa, preço faturado ou capacidade sob carga sustentada.
- **Transferência.** O [piloto](book/campo.qmd) tem 38 observações com alternativas fechadas e ordem invertida. No catálogo, a rota coincidiu com a esperada em 2/12. Não há ganho demonstrado. Faltam sessões independentes em clientes reais, revisão humana cega, comparação com o trabalho humano e repetição operacional por outra pessoa. Para avaliação sem gabarito, entregue [o enunciado](tests/participante.md) e uma cópia de [starter.py](labs/starter.py) chamada work.py.

Os ensaios salvos podem ser reavaliados sem baixar pesos. Uma nova inferência requer servidor e modelo. A aprovação local não publica o livro, não instala skills globais e não promove políticas.


## Arquitetura, aplicação e sete repositórios · 9 de dezembro de 2026

Esta seção corresponde à edição local em oito partes. As entradas seguintes descrevem versões anteriores.

### Fontes e decisões

A [leitura dirigida](book/repositorios.qmd) cobre 50 arquivos dos sete repositórios. Os links apontam para commits. Não executei os projetos externos. A [bibliografia](book/referencias.qmd) registra todos. O teste de referências confere a presença dos vínculos nos documentos locais. A oficina e as [24 fichas](book/palestras.qmd) agora podem ser consultadas separadamente.

### Correções da revisão

- [Regressões](tests/test_review.py) cobrem destino incorreto, saldo após timeout, autorização separada da recuperação, saída malformada e manifesto independente para cobertura. O exemplo de [arquiteturas](book/arquiteturas.qmd) rejeita identificadores repetidos nas duas ordens. [Ferramentas](book/tools.qmd) distingue proposta, comando e recibo.
- A [aplicação](reference/README.md) persiste estado, verifica a aprovação no despacho, recupera confirmações perdidas e testa concorrência, revogação, resultado atrasado e leitura de recibo. A simulação curta da skill continua em memória.
- As skills compartilham um caso e oferecem [decisão de arquitetura](skills/agent-architecture/design.md), [operação](skills/agent-architecture/operations.md), [executor](skills/agent-evals/runner.py) e [critérios de comparação](skills/agent-evals/release.md).

### Medições e limites

Nos casos sintéticos de desenvolvimento, a regra acertou 18/18, o modelo local acertou 16/18 e a política híbrida recuperou o caso ambíguo nas duas repetições. As duas políticas com modelo usaram 18 chamadas cada. Mantive a regra como padrão. O [relato](book/avaliacao.qmd) e os [resultados](reference/evidence/) incluem a decisão de retenção e a nova comparação. O identificador do código medido é `5cf92180eafb668c` segundo a função version da aplicação. Os pesos ficaram fora dos pacotes.

O diagnóstico de jobs compara regras e duas configurações com modelo em quatro exemplos. A delegação encaminhou todos para revisão. Nenhum ensaio estima benefício em tráfego real. O caminho medido usa llama.cpp local. Os adaptadores Apple e Ollama não têm validação de ponta a ponta. Identidades, destino, liberação gradual e incidente são locais. A integração MCP cobre um subconjunto por stdio. Faltam homologação em serviço autenticado, confirmação em famílias inéditas e o [ensaio das skills nos clientes](tests/avaliar-skills.md).

### Verificações executadas

- `make build` passou com 30 testes do handbook e das skills e 20 da aplicação. O verificador conferiu 39 páginas, 3.467 referências locais, 17 sessões e igualdade dos três ZIPs com seus arquivos de origem.
- O validador de formato do Codex aceitou as duas skills. Em extrações temporárias executei os auxiliares, a CI da referência, os dois relatórios medidos, o fluxo de esclarecimento com confirmação perdida e os roteiros de consulta MCP e contexto.
- No Chrome a 390 e 1280 pixels conferi as páginas sem transbordamento horizontal, 48 diagramas por largura, abertura do mapa, navegação da oficina e presença das fichas com seus links. A contagem de links locais não atesta disponibilidade futura de sites externos.

## Oficina AI Engineer · 9 de dezembro de 2026

A [oficina de engenharia de agentes](book/ai-engineer.qmd) aplica o material à arquitetura, implementação e avaliação de um assistente de editais. As 24 transcrições públicas foram segmentadas por tempo para análise temática. A síntese usa leitura dirigida de passagens, confronta demonstrações e ressalvas e diferencia a proposta editorial do relato dos palestrantes. Não houve conferência integral do áudio.

- A edição local passou com 29 páginas, 2.269 referências internas, 17 sessões do curso e dois ZIPs iguais às fontes. Foram conferidas as 48 minutagens nas fichas textuais. Os testes preservam a correspondência entre identificador do vídeo, minutagem e ficha, e a verificação HTML exige as 24 âncoras.
- Os 21 testes passaram. Entre os controles novos estão escrita com confirmação perdida, queda antes do envio, proposta fora do contrato, troca de revisão, revogação de acesso e denominadores distintos para descoberta e aceitação.
- Os dois pacotes passaram no validador de formato do Codex. Os quatro auxiliares Python foram executados a partir de cópias extraídas em diretório temporário.
- Em Chrome com larguras de 390 e 1280 pixels, verifiquei a ausência de transbordamento horizontal nas 29 páginas. Na oficina conferi o diagrama, as 24 seções, os links das fontes e a navegação para as trilhas.
- O controlador usa propostas programadas e um serviço em memória. O [ensaio de descoberta](tests/avaliar-skills.md) ainda requer execuções reais. Estes testes não medem confiabilidade de um modelo, durabilidade em produção ou ganhos reais das skills.

## Revisão das skills por decisão de projeto

As 13 entradas já tratavam de assuntos, mas exigiam escolher entre etapas próximas, como desenhar um benchmark, calibrar o juiz e analisar erros. A revisão mantém duas decisões independentes. Uma define como o sistema deve funcionar. A outra verifica o que aconteceu e se há evidência para mudar. Os guias específicos ficam dentro dos pacotes. O histórico abaixo registra as contagens das edições anteriores.

- O build local verificou 28 páginas, 2.074 referências internas, 17 sessões e dois ZIPs. Os 13 destinos de seção antigos da biblioteca continuam no guia de migração. Os endereços de download mudaram.
- Os 11 testes passaram. Entre os casos negativos há gravação duplicada, divulgação de recibo sem autorização, entrada incompleta e falha crítica oculta por melhora da média.
- Os dois pacotes passaram no validador de formato do Codex. Extraí os ZIPs em uma pasta temporária e executei os dois auxiliares fora do repositório. Os exemplos usam dados sintéticos.
- O teste em Chrome passou nas larguras de 390 e 1280 pixels, incluindo os 43 diagramas.
- A descoberta automática nos três clientes e o impacto em projetos reais continuam sem medição. O [protocolo comparativo](tests/avaliar-skills.md) descreve como testar essas duas hipóteses separadamente.

## Edição temática

As 15 aulas e os dois encontros foram consultados individualmente no NotebookLM. Dois mapas e uma síntese de arquitetura orientaram a organização por assunto. Os materiais de trabalho não foram incorporados ao repositório. O livro usa referências públicas e distingue os estudos originais dos cenários de engenharia construídos para esta edição.

- O build local produziu 28 páginas. A verificação percorreu 2.092 referências internas, incluindo navegação repetida, e comparou os 13 pacotes ZIP com as skills originais.
- Os 23 endereços HTML e os 126 identificadores de seção da edição anterior foram encontrados na nova saída. O mapa de cobertura mantém a correspondência com os vídeos.
- Os 88 destinos HTTPS distintos citados no texto responderam HTTP 200 após redirecionamentos e uma nova tentativa para Terminal-Bench. A disponibilidade pode mudar.
- No Chrome, em 1280 e 390 pixels de largura, foram verificados os 43 diagramas, os cinco ramos e 29 tópicos do mapa, os sete experimentos, a abertura de solução e a ausência de transbordamento horizontal da página. A busca foi testada em desktop. A inspeção visual foi por amostra.
- Cinco testes Python passaram, incluindo a execução dos quatro exemplos Python dos capítulos. O teste de navegador permanece opcional e separado do build básico.

Os simuladores ilustram hipóteses e permitem substituir parâmetros. Eles não medem o desempenho de um modelo real. Não foram executados treinamentos ou benchmarks externos, nem certificadas as instalações dos três clientes de skills. Consulte o histórico de Actions para distinguir a última revisão validada da última publicação no Pages.

---

## Registro da primeira edição

Verificação local em 4 de dezembro de 2026. O resultado remoto de cada revisão aparece nos checks do respectivo pull request.

## Fontes e privacidade

A conversa de trabalho forneceu a síntese inicial. O inventário do NotebookLM e consultas adicionais por grupos de aulas e encontros confirmaram os temas das 17 sessões. O calendário público do CS329Z serviu para vincular gravações, slides e leituras por assunto. A aula de segurança foi incluída e a duplicata da Lecture 13 foi contada uma vez. O [mapa](book/mapa.qmd) documenta o recorte. Foram omitidos identificadores do caderno, links de conversas, projetos pessoais e transcrições.

## Build HTML

- Python 3.14.3 e Quarto 1.6.40. O comando `make build` gerou 23 páginas, índice de busca e 13 pacotes.
- A verificação percorreu 1.404 referências locais, incluindo links repetidos da navegação, arquivos e âncoras. Os 79 destinos HTTPS distintos citados nas páginas responderam HTTP 200 após redirecionamentos. Isso mede disponibilidade no momento da consulta. Não certifica o conteúdo de cada destino.
- Chrome em 1280 × 880 e 390 × 880. As 23 páginas abriram sem transbordamento horizontal da página e os 17 diagramas produziram nós SVG nas duas larguras. Houve inspeção visual por amostra, abertura de solução em RAG e teste da calculadora com valores iniciais, k igual a um e entrada inválida.
- A busca por “learnability” abriu o capítulo de curadoria na visualização de desktop.
- Quatro testes automatizados cobrem probabilidades por enumeração, entradas inválidas, o verificador de revisões e rejeição de uma skill incompleta. O laboratório aceitou os dois controles válidos e rejeitou os três inválidos.

## Skills

Os 13 pacotes passaram pelo validador do projeto e pelo quick_validate do criador de skills do Codex. Os arquivos dos ZIPs foram comparados com os originais. Os procedimentos estão em inglês para facilitar portabilidade. A descoberta automática, as permissões e a execução de ponta a ponta em Codex, Claude Code e Pi dependem de cada instalação e não foram certificadas. O [guia de adaptação](skills/README.md) inclui um roteiro de teste local.

## Limites

A síntese é temática. As notas não substituem as gravações nem uma revisão acadêmica linha a linha. O laboratório usa dados sintéticos e não executa Harbor, treina modelos ou reproduz resultados de papers. A edição foi preparada para revisão em repositório privado sem Pages ativo. Não houve publicação do site.
