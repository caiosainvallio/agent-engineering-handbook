---
name: curate-agent-data
description: "Build or review trajectory datasets and resettable environments for imitation, interactive learning or evaluation."
---

# curate agent data

## Trigger

Build or review trajectory datasets and resettable environments for imitation, interactive learning or evaluation. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Confirm rights, minimize content and record provenance. Separate demonstrations, preferences and interactive environments by intended use.
2. Version initial state, visible observations, actions, receipts and stop reasons. Replay reference, alternate valid and incomplete controls.
3. Group near duplicates and source families before splitting or augmenting. Keep targeted debugging separate from population measurement.
4. Quarantine unstable cases. Inspect rejected samples, label disagreements and reward variation under the current policy.

## Acceptance

Report counts before and after each filter, rights status, split overlap, replay failures and rare-case coverage. Unresolved rights or broken controls exclude release.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
