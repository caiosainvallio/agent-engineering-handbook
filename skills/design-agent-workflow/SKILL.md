---
name: design-agent-workflow
description: "Choose between deterministic code, a fixed workflow and a bounded agent loop when designing or simplifying an agent."
---

# design agent workflow

## Trigger

Choose between deterministic code, a fixed workflow and a bounded agent loop when designing or simplifying an agent. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Write the observable end state and one valid reason to abstain. Draw dependencies before choosing a framework.
2. Implement or specify the cheapest credible baseline. Route known classes, parallelize independent work and delegate decomposition only when branches emerge during execution.
3. Define state ownership, check points, retry semantics and stop conditions. Keep external effects tied to receipts across resumes.
4. Replay identical normal, ambiguous and interrupted cases. Compare cost per resolution, tail latency and critical failures. Recommend the simplest candidate meeting the agreed target.

## Acceptance

Each transition has an owner and an exit. Recovery preserves constraints. Extra autonomy has measured value or is labelled experimental.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
