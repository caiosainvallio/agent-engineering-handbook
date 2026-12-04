# Agent Engineering Handbook

Livro em português brasileiro e duas skills portáveis para projetar, avaliar e operar agentes. Síntese independente das Lectures 1–15 do [Stanford CS329Z](https://cs329z.stanford.edu/) e dos encontros com Andrew Ng e com os criadores do Terminal-Bench. Sem vínculo editorial com Stanford.

[Livro publicado](https://caiosainvallio.github.io/agent-engineering-handbook/) · [Mapa temático desta revisão](book/temas.qmd) · [Correspondência com as aulas](book/mapa.qmd) · [Skills](skills/README.md)

A edição temática organiza o conteúdo por decisões de engenharia. O site acompanha a última publicação manual e pode estar em uma revisão anterior.

|Assunto|Por onde começar|
|---|---|
|Padrões de workflow|[Encadear, rotear, paralelizar, delegar e revisar](book/workflows.qmd)|
|Padrões de agentes|[Comparar ReAct, CodeAct e arquiteturas compostas](book/arquiteturas.qmd)|
|Gestão de contexto e memória|[Escolher o que preservar em cada turno](book/contexto.qmd)|
|Riscos e segurança|[Analisar acidentes, ataques e desalinhamento](book/riscos.qmd)|
|Dados, avaliação e otimização|[Investigar erros](book/andrew-ng.qmd) e [comparar versões](book/benchmarks.qmd)|

O HTML oferece um mapa com ramos expansíveis, diagramas, exercícios comentados e sete experimentos interativos. As simulações usam hipóteses explícitas. Consulte as [referências](book/referencias.qmd) para localizar os estudos e distinguir exemplos didáticos de resultados empíricos.

## Ler e reproduzir

Com Make, Python 3.11+ e Quarto CLI, execute na raiz do repositório. O ambiente de referência usa Python 3.14.3 e Quarto 1.6.40. O build básico usa a biblioteca padrão de Python e os recursos distribuídos com o Quarto.

```sh
make build
python3 -m http.server 8000 --bind 127.0.0.1 --directory book/_book
```

Abra [o livro local](http://127.0.0.1:8000/). Para editar com atualização automática, use `make preview`. Sem Make, execute em ordem `python3 scripts/check.py`, `python3 -m unittest discover -s tests -v`, `python3 book/lab.py`, `quarto render book` e `python3 scripts/check.py --html`. Para reproduzir a partir do zero, use um checkout limpo. O procedimento reproduz o conteúdo e as verificações. Metadados do HTML podem variar por ambiente.

## Aplicar em um projeto

Para desenhar o fluxo, limitar permissões ou revisar a memória, use [agent-architecture](skills/agent-architecture/SKILL.md). Para investigar falhas e decidir entre versões, use [agent-evals](skills/agent-evals/SKILL.md). O [guia de migração](skills/README.md) indica o destino das 13 entradas anteriores. Em um checkout antigo, mova os ZIPs obsoletos de `book/kits` e `book/_book/kits` para fora do projeto antes de reconstruir.

Copie uma pasta de [skills](skills/README.md) ou baixe seu ZIP na biblioteca do livro. O inglês é uma decisão de portabilidade e descoberta entre Codex, Claude Code e Pi. Os exemplos são sintéticos. Adapte ferramentas e critérios às permissões e métricas locais. Nenhuma instalação global é necessária para ler o material.

## Verificar e contribuir

- `make check` valida cobertura, contratos dos pacotes e exemplos executáveis. O validador aceita o subconjunto YAML usado aqui, com nome simples e descrição em aspas duplas.
- `make build` também renderiza o livro e verifica páginas, destinos locais, âncoras e igualdade entre ZIPs e fontes.
- Para repetir o teste visual automatizado, disponibilize Node.js, Playwright e Chrome, sirva o livro como acima e execute `BOOK_URL=http://127.0.0.1:8000/ node scripts/browser.cjs`. A variável opcional `SHOTS` indica uma pasta existente para capturas.
- Ao acrescentar conteúdo, atualize navegação, mapa, referências, vínculos com skills e contagens esperadas nos testes. Use apenas fontes públicas nos links. Remova identificadores pessoais, dados de projetos e materiais restritos antes de versionar.
- Consulte o [registro de verificações](VERIFICACAO.md) para escopo e limitações.

## Revisão e publicação

O [workflow](.github/workflows/book.yml) verifica pull requests e mudanças na main e disponibiliza o artefato `handbook-html` quando o build passa. O HTML gerado fica fora do Git. Para ler o artefato, extraia o ZIP e sirva a pasta que contém index.html.

O Pages está configurado para GitHub Actions. Depois da revisão e do merge, uma pessoa autorizada pode executar **Livro e skills** na main com a opção de publicação marcada. A execução informa a URL efetiva. Push e merge sozinhos não publicam.
