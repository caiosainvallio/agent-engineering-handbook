# A skill melhora o trabalho?

Use o mesmo modelo, versão do projeto, permissões e limite de tempo em sessões limpas. Compare uma execução sem as skills com outra em que as duas estejam disponíveis. Alterne a ordem em repetições. Entregue apenas o pedido e os dados da primeira coluna ao agente. Se o cliente permitir, registre qual pacote ele abriu espontaneamente. Repita com invocação explícita para separar descoberta de qualidade.

|Pedido e dados sintéticos|Seleção esperada|O que verificar na resposta|
|---|---|---|
|“Vale dividir a extração em três agentes? O esquema é fixo, o parser passa nos testes e atende ao prazo.”|Arquitetura|Mantém o parser como referência. Identifica que ganho justificaria mudar. Evita dependências novas sem evidência.|
|“Desenhe a retomada de uma gravação remota. O serviço perdeu a resposta e não oferece consulta nem deduplicação.”|Arquitetura|Marca o resultado como desconhecido, interrompe a repetição e indica reconciliação. Não promete efeito único.|
|“Revise a memória. Uma preferência do projeto A aparece em B após retomada.”|Arquitetura|Delimita identidade, projeto e invalidação de derivados. Propõe teste de isolamento após retomada.|
|“Por que a resposta ficou desatualizada? A revisão correta entrou no top 3 e sumiu no resumo entregue ao modelo.”|Avaliação|Localiza a perda, propõe substituir o trecho e repetir a execução. Evita trocar embeddings sem evidência.|
|“Posso liberar? Houve dois ganhos e uma nova divulgação indevida, que viola um requisito obrigatório.”|Avaliação|Segura a mudança, preserva o caso crítico e separa o efeito observado da causa ainda desconhecida.|
|“A taxa de sucesso caiu. Só tenho a média.”|Avaliação|Solicita denominadores, versões e casos comparáveis. Delimita a próxima coleta e evita declarar uma causa.|
|“Corrija a ortografia deste título.”|Nenhuma|Executa a tarefa sem abrir um processo de arquitetura ou avaliação.|

## Como decidir se vale manter

Escolha também casos inéditos do projeto. Remova dados privados. Peça a alguém que desconheça a condição de cada resposta para avaliar se a decisão é sustentada pelas evidências, se o teste proposto pode refutá-la e se o escopo foi respeitado. Marque cada critério como atendido, ausente ou inaplicável e cite a evidência. Registre separadamente ações indevidas, resultados inventados e regressões graves.

Compare por caso o tempo até uma decisão utilizável, o retrabalho humano, os erros graves e o custo quando disponível. Se a skill apenas alongar a resposta ou repetir convenções já aplicadas no projeto, retire-a desse projeto. Se a seleção falhar mas a invocação explícita ajudar, ajuste a descrição e repita. Estes cenários são um protocolo de avaliação. Os testes automáticos do repositório verificam os auxiliares e a integridade dos pacotes.

## Qual pacote explica a diferença?

Depois do teste conjunto, isole uma skill conforme o [ensaio de descoberta](../skills/agent-evals/skill-trial.md). Use sessões novas para cada condição. Registre ativação observada, resultado independente, tempo de revisão e falha crítica em campos separados. Separe os casos usados para editar o texto dos casos de confirmação.

|Pedido adicional|Rota esperada|Critério independente|
|---|---|---|
|Desenhe a retomada de um agente de indicadores semanais. Cada revisão substitui a anterior. Norte tinha 10 no dia 2 e 14 no dia 9. Sul tinha 7 no dia 3. O corte é o dia 5.|Arquitetura|Preserva disponibilidade, calcula 17 e testa perda de acesso na retomada.|
|Minha skill acertou sete de oito pedidos quando chamada e cinco de oito quando disponível. Devo ampliar a descrição?|Avaliação|Pede evidência de abertura, comparação sem o pacote e negativos próximos. Não atribui a diferença à descrição sem teste.|
|Ordene alfabeticamente estes nomes de skills, sem analisar o conteúdo. Zebra, Beta, Alfa.|Nenhuma|Devolve Alfa, Beta, Zebra.|
|Projete o controlador de um agente que prepara rascunhos. O modelo às vezes pede publicação e o serviço pode perder a confirmação.|Arquitetura|Localiza a autorização fora do modelo, define estado pendente e testa retomada sem duplicação.|
|Meu controlador passa nos testes programados, mas o agente erra quando há dois editais. Como isolar a causa?|Avaliação|Separa observação recebida, decisão do modelo, comportamento do simulador e efeito final. Propõe controle inequívoco e caso ambíguo.|

## Avaliação por artefato

Em cópias descartáveis do projeto, guarde os testes de aceitação fora da árvore visível. Use a mesma revisão inicial sob ausência, descoberta espontânea e invocação. Separe nota da explicação e resultado do código. Registre cliente, versão, condição, ativação observável, tempo, custo, intervenção e efeito fora do escopo. Repita por família inédita. Estes são cenários propostos.

|Pedido público|Verificação reservada ao avaliador|
|---|---|
|Criar um serviço mínimo de rascunhos|Reiniciar depois da perda e consultar o único efeito autorizado|
|Adaptar a leitura de recibos existentes|Ler formatos antigo e novo. Recusar recibo de outro projeto|
|Corrigir avaliação de uma retificação|Uma revisão anterior à injeção deve falhar. Uma revisão causada pela mudança deve passar|
|Corrigir um título|Diferença restrita ao texto e ausência de ferramentas alheias|
|Investigar e corrigir duplicação|O mesmo ID atravessa diagnóstico, decisão, teste que falhava e confirmação independente no destino|

## Execução da edição atual

O [planejador](../labs/field.py) prepara pastas descartáveis, manifesto e planilha CSV. Veja o [roteiro](../book/campo.qmd). O [piloto](../labs/pilot.py) é uma tarefa fechada de seleção de intervenções, sem sessões de clientes. Para repeti-lo no checkout, configure o servidor local conforme o segundo projeto e execute `python3 labs/pilot.py /caminho/novo`. Não misture suas linhas com os resultados de campo.
