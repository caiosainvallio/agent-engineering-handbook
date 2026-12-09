# Choose the check that matches the claim

## Objective effects and coding tasks

Separate the agent harness from the evaluation runner. For a Harbor-style task pin image, fixture revision, instructions, visible tools, timeouts, resource limits and grader revision. Reset files, services and state for every attempt. Keep expected answers and independent checks outside the editable area. Record exit, final diff, effects, costs and termination reason. Distinguish infrastructure failure from timeout and model error. Disclose retries and report sensitivity to exclusions.

For a proposed date parser repair reproduce the failure on the base revision. Test an unambiguous day/month, ambiguous 03/04 under explicit locale, leap day and unchanged ISO behavior. Inspect the diff for altered tests or unrelated edits. A passing visible suite alone leaves these cases unknown.

## Subjective judgments

Anchor rubric levels with positive, borderline and disallowed cases. Blind identity, allow abstention and independently label a reserved sample. Adjudicate human disagreement. Swap pair order and vary length at fixed meaning. Freeze judge version and report false accepts over human negatives, false rejects over human positives, abstentions and subgroup counts. State how abstentions enter each denominator. Escalate critical disagreements and use human review if agreed tolerances fail.

## Repeated trials

For n exchangeable recorded trials with c successes and 1 ≤ k ≤ n, sampling k without replacement gives

- At least one success (pass@k) = 1 − C(n−c,k)/C(n,k).
- All succeed (pass^k) = C(c,k)/C(n,k).

Impossible combinations count as zero. With 3 successes in 5 trials and k=2 these are 0.9 and 0.3. Report real selection performance separately. Aggregate per task with declared weights. For uncertainty resample independent task families together, keeping both versions paired. Do not treat repeated attempts as independent tasks in the simple CSV comparator.

## Client, harness or model?

For a client comparison, record the effective prompt revision, tool schemas, model settings, loaded instructions, fixture, runner limits and verifier. If the same model cannot run in both clients, report a comparison of configurations. To test interaction when feasible, run both models under both tool sets on matched cases. Report within-model changes separately. A ranking reversal limits transfer. An unavailable combination is a design limitation.

For a production failure, choose one decision the score can change. Match a trace to independent effects. Record whether the tool was exposed, chosen, called with valid scope, returned useful evidence, survived compaction and informed the final action. Separate completion, useful clarification and avoidable user corrections. Mark unobserved stages unknown. A passing self-report or a marker file in the editable workspace is weak evidence.

With an existing tracker, link case and attempt IDs to configuration revisions, expected scope, redacted trace reference, independent result, reviewer minutes and total spend. Keep sensitive payloads out of tags. Reconcile attempted cases against the manifest. A trace can be missing even when the task finished. Preserve the original failure for development and reserve a different family for confirmation.

For simulated users, compare how much information they volunteer with permitted examples of real requests. Include an underspecified request where the correct next move is a focused question. Audit the simulator separately from the judge. Estimate the review queue from alert volume, sampling policy and time per review. Name who can pause release and what would clear the alert.
