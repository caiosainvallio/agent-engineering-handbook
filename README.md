# Agent Engineering Handbook

[Verificações do lote](VERIFICACAO.md) · [Avaliação de campo](book/campo.qmd) · [Triagem](book/juizes.qmd)

Livro em português brasileiro e duas skills portáveis para projetar, avaliar e operar agentes. Síntese independente das Lectures 1–15 do [Stanford CS329Z](https://cs329z.stanford.edu/) e dos encontros com Andrew Ng e com os criadores do Terminal-Bench. Sem vínculo editorial com Stanford.

[Livro publicado](https://caiosainvallio.github.io/agent-engineering-handbook/) · [Mapa temático desta revisão](book/temas.qmd) · [Correspondência com as aulas](book/mapa.qmd) · [Skills](skills/README.md)

[Segunda revisão, entregas e critérios pendentes](IMPLEMENTACAO.md)

[Livro completo](https://github.com/caiosainvallio/agent-engineering-handbook/releases/latest/download/handbook-html.zip) · [Editais](https://github.com/caiosainvallio/agent-engineering-handbook/releases/latest/download/editais.zip) · [Investigação de dados](https://github.com/caiosainvallio/agent-engineering-handbook/releases/latest/download/investiga.zip) · [Laboratórios](https://github.com/caiosainvallio/agent-engineering-handbook/releases/latest/download/laboratorios.zip) · [Arquitetura](https://github.com/caiosainvallio/agent-engineering-handbook/releases/latest/download/agent-architecture.zip) · [Avaliação](https://github.com/caiosainvallio/agent-engineering-handbook/releases/latest/download/agent-evals.zip)

## Projetos desta edição

|Comece aqui|Resultado verificável|
|---|---|
|[Editais](reference/README.md)|Aprovação, efeito único, reconciliação e comparação por turno|
|[Investigação de dados](investigation/README.md)|Cortes históricos, cinco estratégias, serviço local com autorização, trabalhador reiniciável e restauração|
|[Laboratórios](labs/README.md)|Construir, diagnosticar, migrar e operar com exercícios incompletos e solução|
|[Avaliar as skills](book/campo.qmd)|Piloto limitado, protocolo em sessões limpas e revisão dos artefatos|
|[Registro de verificação](VERIFICACAO.md)|Medições, contraprovas e limites desta edição|

A edição local acompanha oito etapas de [construção](book/requisitos.qmd) a [operação](book/operacao.qmd). O [assistente de editais](reference/README.md) roda com Python 3.11+ sem credenciais. Execute `python3 reference/ci.py` para testar. Consulte o [ensaio com modelo real](book/avaliacao.qmd), as [24 fichas de palestras](book/palestras.qmd) e a [análise dos oito repositórios](book/repositorios.qmd). A tabela abaixo é um índice temático complementar. O site acompanha a última publicação manual e pode estar em uma revisão anterior.

|Assunto|Por onde começar|
|---|---|
|Padrões de workflow|[Encadear, rotear, paralelizar, delegar e revisar](book/workflows.qmd)|
|Contexto em arquivos|[Comparar três políticas em Editais e ensaiar a retomada](book/arquiteturas.qmd#icm)|
|Padrões de agentes|[Comparar ReAct, CodeAct e arquiteturas compostas](book/arquiteturas.qmd)|
|Gestão de contexto e memória|[Escolher o que preservar em cada turno](book/contexto.qmd)|
|Riscos e segurança|[Analisar acidentes, ataques e desalinhamento](book/riscos.qmd)|
|Dados, avaliação e otimização|[Investigar erros](book/andrew-ng.qmd) e [comparar versões](book/benchmarks.qmd)|
|Curso de avaliação de Marina Wyss|[Testar uma rubrica](book/juizes.qmd#concordancia-revisores) e [reproduzir uma falha de contexto](book/avaliacao.qmd#fonte-oculta)|

O HTML oferece um mapa com ramos expansíveis, diagramas, exercícios comentados e sete experimentos interativos. As simulações usam hipóteses explícitas. Consulte as [referências](book/referencias.qmd) para localizar os estudos e distinguir exemplos didáticos de resultados empíricos.

## Oficina AI Engineer

A [oficina de engenharia de agentes](book/ai-engineer.qmd) aplica 24 palestras ao desenvolvimento de um assistente de editais. O capítulo separa decisões do modelo, garantias do controlador e avaliação do produto. Execute o [controlador simulado](skills/agent-architecture/runtime.md) e o [ensaio de skills](skills/agent-evals/skill-trial.md) com Python local. Exemplos e critérios são adaptações editoriais.

## Ler e reproduzir

Com Make, Python 3.11+ e Quarto CLI, execute na raiz do repositório. O ambiente de referência usa Python 3.14.3 e Quarto 1.6.40. O build básico usa Python, Bash, base de fusos e os recursos do Quarto. Os testes abrem portas efêmeras restritas a loopback. Os modelos, o MLflow e a análise semântica opcional são dispensáveis para o build.

```sh
make build
python3 -m http.server 8000 --bind 127.0.0.1 --directory book/_book
```

Abra [o livro local](http://127.0.0.1:8000/). Para editar com atualização automática, use `make preview`. Sem Make, execute em ordem `python3 scripts/check.py`, `python3 -m unittest discover -s tests -v`, `python3 book/lab.py`, `python3 reference/ci.py`, os testes em `investigation` conforme o Makefile, `python3 labs/check.py labs/solution.py --extra`, `python3 scripts/verify_practice.py`, `quarto render book` e `python3 scripts/check.py --html`. Para reproduzir a partir do zero, use um checkout limpo. O procedimento reproduz o conteúdo e as verificações. Metadados do HTML podem variar por ambiente.

## Aplicar em um projeto

Para desenhar o fluxo, limitar permissões ou revisar a memória, use [agent-architecture](skills/agent-architecture/SKILL.md). Para investigar falhas e decidir entre versões, use [agent-evals](skills/agent-evals/SKILL.md). O [guia de migração](skills/README.md) indica o destino das 13 entradas anteriores. Em um checkout antigo, mova os ZIPs obsoletos de `book/kits` e `book/_book/kits` para fora do projeto antes de reconstruir.

Copie uma pasta de [skills](skills/README.md) ou baixe seu ZIP na biblioteca do livro. O inglês é uma decisão de portabilidade e descoberta entre Codex, Claude Code e Pi. Os exemplos são sintéticos. Adapte ferramentas e critérios às permissões e métricas locais. Nenhuma instalação global é necessária para ler o material.

## Verificar e contribuir

- `make check` valida cobertura, contratos dos pacotes e exemplos executáveis. O validador aceita o subconjunto YAML usado aqui, com nome simples e descrição em aspas duplas.
- `make build` também renderiza o livro e verifica páginas, destinos locais, âncoras e igualdade entre ZIPs e fontes.
- Para repetir o teste visual automatizado, disponibilize Node.js, Playwright e Chrome, sirva o livro como acima e execute `BOOK_URL=http://127.0.0.1:8000/ node scripts/browser.cjs`. A variável opcional `SHOTS` indica uma pasta existente para capturas.
- Ao acrescentar conteúdo, atualize navegação, mapa, referências, vínculos com skills e contagens esperadas nos testes. Use apenas fontes públicas nos links. Remova identificadores pessoais, dados de projetos e materiais restritos antes de versionar.
- Consulte o [registro de verificações](VERIFICACAO.md) para escopo e limitações.

## Publicar uma versão

O [workflow Livro e publicação](https://github.com/caiosainvallio/agent-engineering-handbook/actions/workflows/book.yml) compila o livro, executa os testes e verifica os downloads em cada pull request e push na `main`. O artefato de conferência fica disponível no Actions. A publicação no Pages e no histórico de versões exige uma execução manual.

1. Revise o commit da `main` e consulte as [versões anteriores](https://github.com/caiosainvallio/agent-engineering-handbook/releases).
2. Em **Actions → Livro e publicação → Run workflow**, selecione `main`, informe uma versão estável inédita no formato `vX.Y.Z` e marque **Publicar site e release**. Deixe a opção desmarcada para ensaiar a compilação. Incremente o último número para correções, o segundo para acréscimos compatíveis e o primeiro para mudanças incompatíveis.
3. Confira os jobs de implantação e publicação. O site e os ZIPs vêm da mesma compilação. O fluxo confere o commit e os arquivos no Pages antes de criar a release, depois verifica a tag e os hashes dos downloads.

Para conferir um download, obtenha `SHA256SUMS` e os ZIPs da mesma release e execute `shasum -a 256 -c SHA256SUMS` na pasta dos arquivos. O ZIP `handbook-html.zip` contém o livro e os materiais da edição. As versões dos dois handbooks são independentes.

Se a publicação parar depois da implantação, confira o site, a tag e a lista de releases, inclusive rascunhos. Se o commit ainda for o atual e a versão estiver livre, repita os jobs que falharam. Preserve tags publicadas. Para reverter conteúdo, restaure a versão desejada em uma mudança revisada na `main` e publique com versão superior. A branch `gh-pages`, quando presente, é somente histórica.

## Política de referências

Sempre registre em [referências](book/referencias.qmd) cada repositório usado no handbook. Na [análise](book/repositorios.qmd), vincule o arquivo à revisão exata, indique a decisão que ele informa, a adaptação local, o teste correspondente e o que ficou sem validação. Atualize as leituras das skills quando pertinentes. Verifique licença e atribuição antes de reutilizar código.

## Reprodução técnica

O [ensaio offline](evaluation/README.md) fixa as entradas antes de executar as verificações sintéticas e preserva resultados incompletos.
