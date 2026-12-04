---
name: budget-agent-context
description: "Diagnose slow or unreliable long sessions, allocate tokens and test compaction without losing active constraints."
---

# budget agent context

## Trigger

Diagnose slow or unreliable long sessions, allocate tokens and test compaction without losing active constraints. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Measure input, output, first-token time, total time and cache state on representative traces. Separate tool waits.
2. Reserve output and pending observations first. Pin task, authority and unfinished decisions outside lossy summaries.
3. Keep a scoped event history. Replace bulky observations with retrievable handles, summarize completed work and load optional instructions on demand.
4. Replay with the key fact early, central and late. Compare cold and warm runs, including resumption after compaction.

## Acceptance

The allocation fits the window, referenced evidence remains retrievable and every tested resume preserves scope. Report quality alongside latency.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
