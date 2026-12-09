# Segunda revisão · entregas e critérios de aceite

9 de dezembro de 2026 · Edição local

## Percurso recomendado

Comece com [Investiga](investigation/README.md). Rode `python3 -m investiga demo` dentro de `investigation`. Explique por que o total passou de 17 para 21 e identifique a evidência que permitiria atribuir a mudança a uma causa. Depois execute com `--budget 1`. Compare o que o sistema pode afirmar nos dois casos. Use [arquitetura](skills/agent-architecture/SKILL.md) para mudar uma decisão e [avaliação](skills/agent-evals/SKILL.md) para construir uma tentativa capaz de refutá-la.

## Situação do roadmap

|Entrega|O que ficou demonstrado|Onde conferir|
|---|---|---|
|1. Corrigir evidência e recuperação|Nova coleta por turno, recusa da prévia errada, perda comprovada e retomada em outro processo. A consulta antecipada preserva a aprovação.|[Auditoria](book/auditoria.qmd) e [regressões](reference/tests/test_second.py)|
|2. Integrar as skills|O mesmo contrato atravessa memória e SQLite. A avaliação relê o efeito, verifica o recibo e produz uma decisão com manifesto. Uma troca de registros impede concluir.|[Exercício integrado](book/pratica.qmd), [conversor](skills/agent-evals/from_contract.py) e [testes](tests/test_transfer.py)|
|3. Construir o segundo produto|Investigação com corte histórico, escopo, fontes revisáveis, próxima ferramenta escolhida pela evidência, orçamento, citações e aprovação. Cinco políticas comparadas em dois conjuntos sintéticos.|[Produto](book/investigacao.qmd), [conhecimento](book/temporal.qmd) e [decisão](book/decisoes.qmd)|
|4. Homologar a arquitetura|Serviço autenticado local, trabalhador e destino separados, incidente, concorrência, pausa, compatibilidade, recuperação e restauração. Falta repetição por outro operador em ambiente representativo.|[Procedimento](book/homologacao.qmd), [rastros](book/telemetria.qmd) e [incidente observado](investigation/evidence/incident.json)|
|5. Demonstrar transferência|Quatro exercícios, solução, controles, planejador e piloto executados ou disponíveis. Benefício das skills e autonomia de outro leitor continuam sem confirmação.|[Trilhas](book/trilhas.qmd), [piloto e ensaio de campo](book/campo.qmd) e [instruções do avaliador](labs/README.md)|

## O que mudou nas dez sondas

|Sonda|Decisão e contraprova|
|---|---|
|A|Em `ambiguous` o modelo tentou selecionar e o controlador encaminhou à revisão. Em `missing` a intervenção protegeu o produto. O [verificador editorial](scripts/verify_practice.py) confere os eventos, a atribuição e as tabelas. A coleta antiga permanece histórica.|
|B e J|O avaliador exige testemunho do ponto de falha e confere a prévia efetivamente mostrada. Suprimir a perda ou trocar a prévia quebra o aceite.|
|C|A consulta antes do envio preserva o trabalho. Uma investigação aberta aparece na fila e exige resolução autorizada.|
|D|A revogação invalida a geração do consentimento. Restaurar acesso exige nova aprovação para nova escrita. A consulta do efeito tem autorização própria.|
|E|O [adaptador](reference/editais/policy.py) classifica falhas de transporte e envelope. Um servidor de teste exercita respostas inválidas e lentas.|
|F|O cancelamento prevalece sobre o término tardio. A trilha de uso preserva o observado. Cobrança desconhecida permanece desconhecida.|
|G|O leitor independente distingue recibo estável de recibo vinculado. A troca entre operações falha.|
|H|O [verificador](skills/agent-evals/gate.py) exige proveniência, cobertura e provas declaradas. O resumo histórico não autoriza avanço. Os hashes detectam alterações em relação ao original confiável.|
|I|Chave de intenção repetida com o mesmo conteúdo recupera a operação. Conteúdo divergente conflita. Uma chave nova permite outra intenção.|

Confira [testes das skills](tests/test_second_review.py), [aplicação de editais](reference/README.md) e [registro de verificações](VERIFICACAO.md). O núcleo executa com Python 3.11+ e acesso a portas locais. `make check` reavalia os registros e executa os exercícios distribuídos. `make build` também requer Quarto. Repetir a inferência e exportar para integrações opcionais requer as dependências descritas em cada projeto.

## Como encerrar a validação externa

1. Reserve incidentes novos e uma amostra de trabalho real autorizada. Registre tempo, retrabalho e custo do procedimento humano, da regra e do agente. Defina os limites antes de observar o resultado.
2. Peça a outro operador que reproduza o incidente apenas pelo procedimento publicado. Registre pendências, efeitos no destino, tempo até recuperação e qualquer instrução que precisou ser fornecida fora do guia.
3. Execute as condições de campo em sessões limpas dos clientes usados no trabalho. Entregue os artefatos sem revelar a condição a quem julga. Preserve falhas e custos desconhecidos. O piloto de escolha fechada teve seleção esperada em apenas 2/12 oportunidades no catálogo.
4. Entregue o terceiro caso sem solução a um leitor independente. Se ele já conhece o caso, reserve outra família. Exija mudança, teste de regressão, recuperação e explicação das limitações. Incorpore cada ponto de confusão ao livro ou à skill responsável e repita em casos inéditos.

Até lá, mantenha as regras como padrão nos dois exemplos. As medições não autorizam implantação em produção nem demonstram ganho de produtividade das skills.
