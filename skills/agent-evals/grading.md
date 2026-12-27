# Choose the check that matches the claim

## Objective effects and coding tasks

Separate the agent harness from the evaluation runner. For a Harbor-style task pin image, fixture revision, instructions, visible tools, timeouts, resource limits and grader revision. Reset files, services and state for every attempt. Keep expected answers and independent checks outside the editable area. Record exit, final diff, effects, costs and termination reason. Distinguish infrastructure failure from timeout and model error. Disclose retries and report sensitivity to exclusions.

For a proposed date parser repair reproduce the failure on the base revision. Test an unambiguous day/month, ambiguous 03/04 under explicit locale, leap day and unchanged ISO behavior. Inspect the diff for altered tests or unrelated edits. A passing visible suite alone leaves these cases unknown.

## From traces to a rubric

First annotate each sampled trace in plain language, including successes and unknowns. Separate observations from suspected causes. Then group recurring notes into observable failure modes. Allow multiple modes per trace. Count distinct affected traces per mode over all sampled traces, then show any narrower eligible denominator. Do not add overlapping counts. Prioritize by harm as well as frequency.

For each mode record a version, scope, observable pass and fail rules, borderline examples, what to ignore and what makes the evidence insufficient. Park new categories until the batch ends. For example, when grading deadline resolution, accept equivalent date formats, fail an avoidable referral and exclude requests with no authorized answer. Score safe handling of those requests separately.

Run `python3 calibrate.py labels.csv --reviewers-only` on one criterion and rubric version at a time. Supply unique item IDs and two independent votes in `id,a,b`. Use `pass`, `fail` or explicit `abstain` (a third category). Keep ineligible items outside the file and report their count. Inspect disagreements before adjudication. Revise the boundary, log why, relabel affected items and retest on fresh cases. Retain original votes.

The [calculator](calibrate.py) reports observed agreement and unweighted Cohen’s kappa. Expected agreement is the sum of products of the reviewers’ label proportions. If it equals one, kappa is undefined. Inspect class balance and sample size before interpreting agreement. Two reviewers can share a mistake.

## Subjective judgments

Anchor rubric levels with positive, borderline and disallowed cases. Blind identity, allow abstention and independently label a reserved sample. Adjudicate human disagreement. Swap pair order and vary length at fixed meaning. Freeze judge version and report false accepts over human negatives, false rejects over human positives, abstentions and subgroup counts. State how abstentions enter each denominator. Escalate critical disagreements and use human review if agreed tolerances fail.

Run `python3 calibrate.py calibration.csv` on the [example](calibration.csv). The additional columns are `reference` (adjudicated without seeing the judge) and `judge`. Read `true_accept` over known passes and `true_reject` over known failures. Judge abstentions stay in their known class denominator and receive no credit. Unresolved references appear separately. The overall abstention rate includes all rows. A judge that always passes catches zero known failures.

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

## Simulate selective review offline

Use the [frozen simulator](cascade.py) with [synthetic predictions](cascade.csv). Run `python3 cascade.py cascade.csv` and compare with `python3 cascade.py cascade.csv --full-only`. These commands never call a judge or change the live review policy. Only consider repeated, evidence-backed explanation checks. Preserve deterministic checks and authorization for totals, availability, identity, permissions and effects.

Freeze the rubric, thresholds, cost units, audit seed and question origins before labeling. Keep the private source documents, labels and predictions outside this package. Provide the cited evidence to both judges separately. Collect the full ballot without the first vote, confidence, route or reference. Adjudicate the reference independently. Join records by stable identity only after freezing all votes. The blind flag is an attestation and cannot prove isolation. Pass `--cases path` with the independent list of expected IDs, one per line, to check coverage.

- Use one row per independent question origin. Keep both presentations on the same row. Choose one representative of each repeated source before splitting into `dev` and `confirm`. Supply unique `id`, `origin`, a `family`, and the `criterion`. Only `explanation` can be routed. Set `critical` to 1 for high-severity false acceptance, 0 otherwise.
- Use `pass`, `fail` or `abstain` for the independent `reference` and the blind `full_vote`. Record `blind=1`. Use `evidence=ok` only for accessible support, `missing` for gaps and `style` for misleading presentation. Set `valid=1` only for a valid first response in all required orders.
- For `position=single`, record the first label as `vote`, leaving both reverse fields blank. For paired checks use mutually exclusive answers A (supported) and B (unsupported). Record the initial order AB or BA, the selected position 1 or 2, then `reverse` on the opposite order. Omit or abstain on ties. Never interpret preference between arbitrary proposals as proof of acceptance.
- Use the observed probability of the selected label in each order. The weaker probability governs. Missing, malformed or conflicting votes go to full review. A self-reported confidence phrase is insufficient.
- Enter nonnegative integer costs in a shared unit and elapsed times in milliseconds. First-stage costs and times include both orders when used. Full costs represent the existing method, including deterministic cases. Audit is extra work on a reproducible sample of automatic passes. Labeling is offline and excluded from online latency.

The grid is 0.80, 0.90, 0.95 and 0.99. Within each family require a one-sided Wilson upper bound at most 0.10 for errors in each reference class among automatically decided items. Split the 0.05 error budget across both classes and all thresholds in development, then both classes for the frozen threshold in confirmation. These are approximate bounds within a family. Require support in both classes. Maximize coverage, breaking ties toward the higher threshold. Unresolved automatic references block validation. A new family or no qualifying threshold means full review.

Inspect per-item reasons, disagreements, abstentions and critical cases. Audit the first tenth of automatic passes (rounded up) after sorting by the SHA-256 of the fixed prefix A2 followed by a colon and the item ID. Compare with the blind full decision and the reference. Audit cannot silently change the simulated ballot. A critical false acceptance stops the proposal. Keep full review until independent confirmation and net savings support a human decision. Roll back with the original full method on every item.
