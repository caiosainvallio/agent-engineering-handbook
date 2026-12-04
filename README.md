# Agent Engineering Handbook

Livro em português brasileiro e 13 skills portáveis para projetar, avaliar e operar agentes. Síntese independente das Lectures 1–15 do [Stanford CS329Z](https://cs329z.stanford.edu/) e dos encontros com Andrew Ng e com os criadores do Terminal-Bench. Sem vínculo editorial com Stanford.

**Comece pelo [mapa das 17 sessões](book/mapa.qmd)**, pelo [catálogo de skills](skills/README.md) ou pelo [laboratório](book/laboratorio.qmd). O livro HTML inclui busca, percursos de leitura, diagramas Mermaid, tabelas, exercícios com soluções recolhíveis, calculadora de confiabilidade, glossário e [referências por aula](book/referencias.qmd).

## Ler e reproduzir

Com Make, Python 3.11+ e Quarto CLI, execute na raiz do repositório. O ambiente de referência usa Python 3.14.3 e Quarto 1.6.40. O build básico usa a biblioteca padrão de Python e os recursos distribuídos com o Quarto.

```sh
make build
python3 -m http.server 8000 --bind 127.0.0.1 --directory book/_book
```

Abra [o livro local](http://127.0.0.1:8000/). Para editar com atualização automática, use `make preview`. Sem Make, execute em ordem `python3 scripts/check.py`, `python3 -m unittest discover -s tests -v`, `python3 book/lab.py`, `quarto render book` e `python3 scripts/check.py --html`. Para reproduzir a partir do zero, use um checkout limpo. O procedimento reproduz o conteúdo e as verificações. Metadados do HTML podem variar por ambiente.

## Aplicar em um projeto

Copie uma pasta de [skills](skills/README.md) ou baixe seu ZIP na biblioteca do livro. O inglês é uma decisão de portabilidade e descoberta entre Codex, Claude Code e Pi. Os exemplos são sintéticos. Adapte ferramentas e critérios às permissões e métricas locais. Nenhuma instalação global é necessária para ler o material.

## Verificar e contribuir

- `make check` valida cobertura, contratos dos pacotes e exemplos executáveis. O validador aceita o subconjunto YAML usado aqui, com nome simples e descrição em aspas duplas.
- `make build` também renderiza o livro e verifica páginas, destinos locais, âncoras e igualdade entre ZIPs e fontes.
- Para repetir o teste visual automatizado, disponibilize Node.js, Playwright e Chrome, sirva o livro como acima e execute `BOOK_URL=http://127.0.0.1:8000/ node scripts/browser.cjs`. A variável opcional `SHOTS` indica uma pasta existente para capturas.
- Ao acrescentar conteúdo, atualize navegação, mapa, referências, vínculos com skills e contagens esperadas nos testes. Use apenas fontes públicas nos links. Remova identificadores pessoais, dados de projetos e materiais restritos antes de versionar.
- Consulte o [registro da primeira edição](VERIFICACAO.md) para escopo e limitações.

## Revisão e publicação

O [workflow](.github/workflows/book.yml) verifica pull requests e mudanças na main e disponibiliza o artefato `handbook-html` quando o build passa. O HTML gerado fica fora do Git. Para ler o artefato, extraia o ZIP e sirva a pasta que contém index.html.

A publicação é manual e depende de autorização, disponibilidade do Pages no plano e configuração do repositório. Confira a audiência do site, que pode ser pública mesmo com código privado. Depois da revisão e do merge, um responsável autorizado pode selecionar GitHub Actions como origem nas configurações do Pages e executar **Livro e skills** na main com a opção de publicação marcada. A execução informa a URL efetiva. Push e merge sozinhos não publicam.
