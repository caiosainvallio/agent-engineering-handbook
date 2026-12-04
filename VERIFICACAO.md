# Registro de verificações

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
