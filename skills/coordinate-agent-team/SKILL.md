---
name: coordinate-agent-team
description: "Decide whether to split work among agents and specify delegation, handoffs and integration where tasks share state."
---

# coordinate agent team

## Trigger

Decide whether to split work among agents and specify delegation, handoffs and integration where tasks share state. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Draw dependencies and estimate the single-agent baseline. Keep tightly coupled steps together.
2. Choose independent, centralized, peer or hybrid coordination. Distinguish returning a result from transferring control.
3. Record owner, inputs, allowed writes, deadline, evidence and status in a ledger. Isolate edits and appoint one integrator.
4. Bound retries and total spend across workers. Replay with a missing worker and conflicting evidence. Compare quality, wall time, duplication and total cost.

## Acceptance

Each write has one owner. Conflicts have a resolution or explicit escalation. Recommend splitting only under a stated advantage and budget.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
