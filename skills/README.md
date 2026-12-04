# Como usar as skills

As skills estão em inglês para facilitar o reúso entre ferramentas e preservar os termos de busca. Responda ao usuário no idioma do projeto. Cada pacote contém instruções, modelo preenchível, exemplo e referências públicas.

|Ambiente|Destino no projeto|Como adaptar|
|---|---|---|
|[Codex](https://developers.openai.com/codex/skills/)|`.agents/skills/<nome>/`|Peça a skill pelo nome ou use o seletor de skills.|
|[Claude Code](https://code.claude.com/docs/en/skills)|`.claude/skills/<nome>/`|Invoque com `/<nome>` quando disponível.|
|[Pi](https://pi.dev/)|`.pi/skills/<nome>/`|Recarregue a sessão e use `/skill:<nome>` quando disponível.|

Extraia ou copie **a pasta inteira** para um destino livre. Preserve caminhos relativos e confira a descoberta na versão instalada. Se o cliente não descobrir a pasta, peça explicitamente que leia o SKILL.md e resolva os anexos em relação a ele. Mapeie leitura, edição e testes para as ferramentas locais. A instalação não concede permissões. Evite instalar duas cópias com o mesmo nome.

Para um teste de adaptação, abra uma sessão em um projeto descartável, apresente o pedido de example.md sem a resposta e compare a saída com os critérios. Repita com evidência ausente e verifique se o agente registra a lacuna. A validação estrutural do repositório não comprova descoberta ou comportamento em cada cliente.

- [design-agent-workflow](design-agent-workflow/SKILL.md)
- [budget-agent-context](budget-agent-context/SKILL.md)
- [evaluate-agent-retrieval](evaluate-agent-retrieval/SKILL.md)
- [specify-agent-tools](specify-agent-tools/SKILL.md)
- [govern-agent-memory](govern-agent-memory/SKILL.md)
- [coordinate-agent-team](coordinate-agent-team/SKILL.md)
- [optimize-agent-policy](optimize-agent-policy/SKILL.md)
- [curate-agent-data](curate-agent-data/SKILL.md)
- [design-agent-evals](design-agent-evals/SKILL.md)
- [calibrate-agent-judge](calibrate-agent-judge/SKILL.md)
- [bound-agent-actions](bound-agent-actions/SKILL.md)
- [evaluate-coding-harness](evaluate-coding-harness/SKILL.md)
- [triage-agent-errors](triage-agent-errors/SKILL.md)
