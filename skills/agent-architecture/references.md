# Background

Public sessions from [Stanford CS329Z](https://cs329z.stanford.edu/). Procedures, thresholds and examples are editorial adaptations.

- [Introduction — What Are Agentic Systems?](https://youtu.be/DGI4vucR71w) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf)
- [Frameworks & Orchestration](https://youtu.be/q0Q-Hy8TTps) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf)
- [Agent Design Patterns & Scaffolds](https://youtu.be/JC_pLC5EX_w) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf)
- [Multi-Agent Systems](https://youtu.be/TlX_ft_PQIM) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf)
- [LLMs for Builders](https://youtu.be/Vr1NzH8bT44) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf)
- [Retrieval-Augmented Generation (RAG)](https://youtu.be/psLc-46GqY0) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf)
- [Agent Memory Architectures](https://youtu.be/qh5tP6PBZ6U) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf)
- [Tool Use & Function Calling](https://youtu.be/s0S38lz6O7M) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf)
- [Agent Safety & Guardrails](https://youtu.be/svGRZtwuUs4) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf)

## Context across turns

Marina Wyss, AI Evals Full Course. [Evidence from earlier turns](https://youtu.be/yeigEJPhag0?t=3305) and [missing retrieval after a prompt change](https://youtu.be/yeigEJPhag0?t=3849) inform the replay controls in [context design](context.md).

## AI Engineer

These talks inform the field tests. Examples, thresholds and procedures in this package are editorial adaptations.

- [Context Engineering for Complex Codebases: Research, Plan, Implement](https://ai.engineer/talks/rmvDxxNubIg-context-engineering-for-complex-codebases)
- [The New Job of the Data Team Is Providing Context to AI — George Fraser, Fivetran](https://ai.engineer/talks/jluFLznjXSo-new-job-data-team-is-providing-context)
- [Citation Needed: Provenance for LLM-Built Knowledge Graphs](https://ai.engineer/talks/H7puB0RwJMM-citation-needed-provenance-llm-built-knowledge)
- [Two Roads to Durable Agents: Replay vs. Snapshot — Eric Allam, Co-founder, Trigger.dev](https://ai.engineer/talks/svCnShDvgQg-two-roads-durable-agents-replay-vs-snapshot)
- [Don't Build Agents, Build Skills Instead – Barry Zhang & Mahesh Murag, Anthropic](https://ai.engineer/talks/CEvIs9y1uog-agent-skills)
- [AI on Your Lakehouse: Context Comes in Shapes, Not Queries](https://ai.engineer/talks/kRkcNOsRyYg-ai-on-your-lakehouse-context-comes)
- ["Data readiness" is a Myth: Reliable AI with an Agentic Semantic Layer — Anushrut Gupta, PromptQL](https://ai.engineer/talks/1nOTQsfe1RU-data-readiness-is-myth-reliable-ai-agentic)
- [RAG Evaluation Is Broken! Here's Why (And How to Fix It)](https://ai.engineer/talks/Ywl4LsvHKzU-rag-evaluation-is-broken-heres-why-fix)
- [Memory Harnesses for Long-Running Research Agents](https://ai.engineer/talks/R3-anFK1YM8-memory-harnesses-long-running-research-agents)
- [One Rule, One Throwaway Skill: Agent Migrations with ast-grep — Justin Poehnelt, Helen’s Foundry](https://ai.engineer/talks/BLXKd0IUqM8-one-rule-one-throwaway-skill-agent-migrations)
- [Agentic Security: Permissions, Provenance, and the Agent Supply Chain](https://ai.engineer/talks/yWS0udrIOc8-agentic-security-permissions-provenance-agent)
- [Combine Skills and MCP to Close the Context Gap](https://ai.engineer/talks/JT3OzDKrucU-combine-skills-mcp-close-context-gap)
- [You Can't Tell What an Agent Skill Will Do by Reading It - Roey Ben Chaim, Zenity](https://ai.engineer/talks/_7P580m4kPY-you-cant-tell-what-agent-skill-will)
- [The Rise of the Agent Workforce: Rethinking Agent Infrastructure — Ankit Mathur, Databricks](https://ai.engineer/talks/1KedACPCONk-rise-agent-workforce-rethinking-agent)
- [Turning Agent Memory Into Skills That Work — Will Lyon, Neo4j](https://ai.engineer/talks/XPj3mIKEtI4-turning-agent-memory-into-skills-that-work)


## Engineering examples by decision

Pinned reading, not runtime dependencies. Record the revision, adaptation, counterexample and local result when transferring a pattern.

- [Approval integrity](https://github.com/microsoft/ai-agents-for-beginners/blob/ee20681bf677292124454a047e8c1908305fced3/18-securing-ai-agents/code_samples/human-authorization-receipts.ipynb) · [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners/blob/ee20681bf677292124454a047e8c1908305fced3/18-securing-ai-agents/code_samples/test_signed_receipts.py)
- [Action and observation](https://github.com/huggingface/agents-course/blob/cab39fb8dc2e9ea60fa356040c7e8f6e5bbd196a/units/en/unit1/dummy-agent-library.mdx) · [huggingface/agents-course](https://github.com/huggingface/agents-course/blob/cab39fb8dc2e9ea60fa356040c7e8f6e5bbd196a/units/en/unit1/observations.mdx)
- [Concurrent messages](https://github.com/langchain-ai/langchain-academy/blob/c91e13b761d58623e331d4019ede9d24157b342d/module-6/double-texting.ipynb) · [langchain-ai/langchain-academy](https://github.com/langchain-ai/langchain-academy/blob/c91e13b761d58623e331d4019ede9d24157b342d/module-3/time-travel.ipynb)
- [Context pressure](https://github.com/langchain-ai/lca-deepagents/blob/a0bc0a9c58b0e0109d3faceb190c45a1520bb0f0/python/m3/m3.1_summarization.py) · [langchain-ai/lca-deepagents](https://github.com/langchain-ai/lca-deepagents/blob/a0bc0a9c58b0e0109d3faceb190c45a1520bb0f0/python/m5/sales_assistant/subagents.py)
- [Tool interface](https://github.com/nirdiamant/genai_agents/blob/263bf621682c51dadcf6efe9a5be1435ee6b9ae3/all_agents_tutorials/designing_tools_for_agents.ipynb) · [nirdiamant/genai_agents](https://github.com/nirdiamant/genai_agents/blob/263bf621682c51dadcf6efe9a5be1435ee6b9ae3/all_agents_tutorials/agent_while_loop_from_scratch.ipynb)
- [Index replacement](https://github.com/NirDiamant/agents-towards-production/blob/aaf3a2c23175339af1b6b612bbed35e7a5ead199/tutorials/durable-rag-ingestion-inngest/test_reingest.py) · [NirDiamant/agents-towards-production](https://github.com/NirDiamant/agents-towards-production/blob/aaf3a2c23175339af1b6b612bbed35e7a5ead199/tutorials/durable-rag-ingestion-inngest/pipeline.py)
- [Bounded review](https://github.com/anthropics/claude-cookbooks/blob/8ad5de647d4f0f50c95d74aabc8aa20a3f70cdd3/patterns/agents/evaluator_optimizer.ipynb) · [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks/blob/8ad5de647d4f0f50c95d74aabc8aa20a3f70cdd3/tool_evaluation/tool_evaluation.ipynb)

## Workspace handoff

[Van Clief and McDermott](https://arxiv.org/abs/2603.16021v2) and the [ICM Architect walk test](https://github.com/RinDig/icm-architect/blob/8bc2f5610d3843b3ffa31a142effe6b6337fef3c/SKILL.md) motivate testing a handoff from files. [Gloaguen et al.](https://arxiv.org/abs/2602.11988v3) motivate measuring success and cost together on the actual task.
