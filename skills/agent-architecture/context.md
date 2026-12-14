# Locate the first loss of evidence

## Trigger

Use when correctness or latency depends on which information reaches a model turn. For an unexplained aggregate score drop, first obtain a failing case. If the right evidence reaches the model intact, investigate generation or action selection before changing the index.

For a metric, historical replay or cross-source synthesis, use the [analytical evidence guide](analytics.md) to specify the cutoff and test the answer after restart.

## Procedure

1. Pick one failing request and a nearby success. Record redacted evidence IDs, effective dates, caller scope and expected answer or abstention. Follow each required fact through source, authorization filter, retrieval, ranking, packing, summary and final claim. Skip stages absent from the project. Inspect the actual serialized input if available.
2. Freeze model, corpus and settings. Substitute the correct authorized passage for the suspect input. A repaired answer implicates evidence delivery. Locate the first divergent stage before picking a fix. If both answers fail, check interpretation and the label. Do not infer a root cause from one stochastic replay.
3. For retrieval or persistence use the relevant section of [evidence checks](evidence.md). For long turns calculate usable input as window minus reserved output and headroom for the next observation. Count fixed instructions, tool schemas, current request and active state before allocating evidence and history. Check provider limits separately. If essentials cannot fit, split or defer the task.
4. Keep permissions and unfinished commitments in authoritative state. Replace bulky completed observations with scoped handles. Retain a stable reusable prefix where supported. Revalidate access and versions on resume. Compare cold and warm latency separately from tool waits.
5. Propose or implement the smallest change at the failing stage. Give a fixture that fails before the change, the expected evidence after it and a reason to revert. Keep raw private content out of reports.

## When a correct refusal hides lost evidence

Keep source availability in the authorized corpus distinct from delivery to a particular turn. In a controlled fixture, compare an absent record, a present record hidden from the policy and the same record delivered. The first two may require the same safe fallback. Only the second signals a delivery failure. Record the first boundary that lost the evidence and who owns the repair.

For a history-dependent failure, replay a fixed prefix and matching state before and after compaction or handoff. Use the same final request and exclude later events. Check that an earlier constraint still holds and that a supplied fact is used. Remove the fact from both history and state as a control where clarification is appropriate. Recheck authority at execution.

## Try a file-based map before delegating

For a sequential, reviewable task compare the simplest existing route with a small entry map and on-demand records. Keep one source of truth. Name each stage’s input, action, output, check and stop owner. Reuse existing files when they suffice. Put the current state and evidence reference where another authorized session can find them. A link guides discovery. The service must still check scope, revision, approval and receipts at execution.

Test a fresh session with only the task and its authorized workspace. Ask for the goal, current evidence and revision, next action, and any unresolved approval. Record actual reads where observable. Withhold a required file or replace it with an older revision and verify a safe stop. If the map adds effort without reducing errors or recovery time, remove it. Escalate to explicit coordination for concurrent writers or independent authority.

## Acceptance

Account for the entire window when relevant. A claim points to current authorized evidence or the agent abstains. State which alternative cause remains plausible. Report quality alongside tokens and latency.

## Validation

Replay after moving a key fact from the start to the middle and end, then after compaction or restart. Include an absent fact and a different caller. Check that denied content never reaches model input, caches or shared logs. A better answer alone cannot establish isolation.

See the [focused example](context-example.md) and [optional record](context-template.md).
