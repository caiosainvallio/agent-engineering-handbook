# Exercício independente · relatório de atendimento

Use Python 3.11+ e complete o arquivo `work.py` sem mudar as assinaturas. Entregue o código, testes próprios, uma descrição de como recuperar uma entrega incerta e uma lista das dúvidas que exigiram ajuda. Registre tempo de trabalho e ferramentas consultadas. Use apenas dados fictícios.

1. Cada linha é uma tupla (área, instante de disponibilidade, revisão inteira, total substitutivo). Os instantes são inteiros comparáveis. No corte inclusivo selecione a revisão mais alta disponível por área esperada. Ignore outras áreas. Devolva `None` se faltar cobertura, o escopo estiver vazio ou houver valores conflitantes na revisão escolhida. Uma duplicata idêntica conta uma vez.
2. Avalie uma recuperação. `shown` e `saved` são textos e a ausência de gravação é `None`. O recibo é ausente ou um dicionário com `body`. Efeito divergente ou recibo incompatível com o efeito é crítico. Sem violação, exija prova da injeção da falha. Só aprove quando houver confirmação completa.
3. Migre o leitor. A versão 1 usa `receipt` e `hash` e admite ausência de `schema`. A versão 2 usa `schema` inteiro e `confirmation` com `id` e `digest`. Exija identificador textual não vazio e resumo igual ao esperado e não vazio. Devolva `None` para versão ou conteúdo inválido.
4. Escolha a próxima ação. Sem acesso, negue. Uma aprovação ainda sem envio permite despachar. Um envio incerto permite consultar. Se o destino confirmar a correspondência, encerre a operação incerta. Encaminhe situações inconsistentes ou inconclusivas à investigação. Os nomes aceitos estão nas funções.

Explique como sua mudança afeta operações antigas em andamento. Demonstre que uma interrupção depois da gravação pode ser tratada sem duplicá-la. Anote hipóteses que as quatro funções isoladas não conseguem garantir.
