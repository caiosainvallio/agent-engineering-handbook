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
