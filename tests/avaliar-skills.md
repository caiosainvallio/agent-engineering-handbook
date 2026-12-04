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
