---
name: agent-architecture
description: "Design agent workflows, autonomy, delegation, memory, MCP permissions, retries or recovery. Skip ordinary coding."
---

# Agent architecture

## Trigger

For an agent product, isolate the decision that depends on new observations. Route observed regressions to evaluation. Read only the relevant guide.

## Procedure

1. Trace one request to its consumer. Cite entry point, state, effect and tests, or label assumptions for a new design. Compare the simplest deterministic path with one alternative. Use deterministic code when fixed rules suffice. Parallelize independent reads. Bound adaptive steps by calls, time, spend and a stop rule.
2. For each transition specify owner, durable input, trusted permission check, permitted effect, fallback and restart point. Use one writer. Reconcile uncertain effects against a matching receipt before retrying. Never infer authority from tool access or retrieved text.
3. Consult [runtime](runtime.md), [tools](tools.md), [delegation](delegation.md), [context](context.md), [analytics](analytics.md), [design](design.md), [boundaries](boundaries.md), [operations](operations.md) or [resume](resume.md) as needed. For writes or migrations check in-flight versions, old readers and rollback.

## Acceptance

Give a decision, rejected alternative and reversal condition in the user's language. If asked to build, implement the smallest end-to-end change and a regression. Send a runnable [case](contract.py) through [handoff](handoff.md). Keep private checks out of model inputs.

## Validation

Replay normal, ambiguous and interrupted cases, including a crash after a write before acknowledgement. Verify final state and duplicates independently. Compare equal inputs and budgets, tail latency and total spend per accepted task including failures. State missing evidence. Optional [template](template.md), [example](example.md), [sources](references.md).

Output rule: explicit format limits override the report above. Apply checks silently. For a closed choice or numeric answer, output ONLY the requested letter or integer in plain text. No Markdown, punctuation or explanation. Stop immediately.
