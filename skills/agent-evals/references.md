# Background

Public sessions from [Stanford CS329Z](https://cs329z.stanford.edu/). Procedures, thresholds and examples are editorial adaptations.

- [Evaluation Fundamentals & Benchmark Design](https://youtu.be/_iVIugwpiUI) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf)
- [Guest Lecture: Terminal-Bench](https://youtu.be/7GW-9ug2nvw) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf)
- [Fireside Chat with Andrew Ng](https://youtu.be/aDHf1r6ZZRA)
- [LLM-as-Judge & Evaluation Infrastructure](https://youtu.be/J61-q-mk9y0) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf)
- [Coding & Software Agents](https://youtu.be/kx6314HoVPI) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf)
- [What Data Do Agents Need?](https://youtu.be/HbgZFwWj4vY) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf)
- [Data Selection & Quality](https://youtu.be/y2cwbmOy12U) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf)
- [Optimization](https://youtu.be/e_m99aR7_3Q) · [Slides](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf)

## Error analysis and calibration

Marina Wyss, [AI Evals Full Course](https://www.marinawyss.com/blog/ai-evals-course). See [rubric agreement](https://youtu.be/yeigEJPhag0?t=1458) and [reviewing changed answers](https://youtu.be/yeigEJPhag0?t=3849). See the [definition of Cohen’s kappa](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) for the unweighted calculation.

## AI Engineer

These talks inform the field tests. Examples, thresholds and procedures in this package are editorial adaptations.

- [Don't Ship Skills Without Evals](https://ai.engineer/talks/0vphxNt4wyk-dont-ship-skills-without-evals)
- [What if the harness mattered more than the model? - Aditya Bhargava, Etsy](https://ai.engineer/talks/2e9ANoOEn28-what-if-harness-mattered-more-than-model)
- [How I deleted 95% of my agent skills and got better results — Nick Nisi, WorkOS](https://ai.engineer/talks/vy7o1g2iHY8-pruning-agent-skills)
- [Building Great Agent Skills: The Missing Manual](https://ai.engineer/talks/UNzCG3lw6O0-building-great-agent-skills)
- [Build Evals That Actually Matter - Nick Ung & Akshay Sharma, Lyft](https://ai.engineer/talks/3z2uT5aDx_Y-build-evals-that-actually-matter)
- [Don't Trust Your AI Agents. Test Them Like a Scientist — Stephanie Jarmak, Omni Analytics](https://ai.engineer/talks/A3FL_zTQKU0-dont-trust-your-ai-agents-test-them)
- [Taming Rogue AI Agents with Observability-Driven Evaluation](https://ai.engineer/talks/xJXm4Wcw4m8-taming-rogue-ai-agents-observability-driven)
- [Engineer Your Coding Agents Like Any Other System — Zach Lloyd, Warp](https://ai.engineer/talks/0LeT996Hz3E-engineer-your-coding-agents-like-any-other)
- [Combine Skills and MCP to Close the Context Gap](https://ai.engineer/talks/JT3OzDKrucU-combine-skills-mcp-close-context-gap)
- [How long can your skills be before your agent forgets what you told it? — Laurie Voss, Arize AI](https://ai.engineer/talks/XzJD1bvXKjs-long-your-skills-be-before-your-agent)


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
