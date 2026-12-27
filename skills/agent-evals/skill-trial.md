# Does this skill change the result?

Choose the decision first. A team convention may remain useful after a model learns the underlying task. Score the convention separately. For a temporary migration, define what completion would let the team retire the instructions.

## Three conditions

Use matched, clean sessions with the same model, runner, tool access, budget, data and neighboring skills. Rotate order. Keep expected routes and grading keys away from the agent. Include ordinary requests, paraphrases, a nearby request for a different skill and a request that needs neither. Hold back new cases for confirmation.

- **Absent** removes only the target package and any cached copy. Measure the independent outcome.
- **Available** exposes normal discovery. Record whether the agent opened the target and relevant attachment, if observable.
- **Explicit** names the target for applicable requests. This probes execution when directed. The extra instruction can itself change behavior, so confirm a suspected discovery problem with a description-only change.

For each attempt record case, condition, versions, expected route, observed load (yes/no/unknown), outcome, forbidden effects, time and cost. Verify files, receipts or answers against a separate key. Missing telemetry is unknown. A mention in the answer is weak evidence of loading.

## Read the disagreements

Report loads among observable eligible cases and unwanted loads among observable ineligible cases, with unknown counts for both. Report accepted tasks over all attempted tasks per condition, including missed triggers. Keep critical effects visible. Compare absent with available for practical value. Use [paired outcomes](comparison.md) for one matched result per case, keeping route logs separately.

|Observation|Next discriminating test|
|---|---|
|Explicit succeeds, available misses|Change discovery wording alone and include the adjacent negative.|
|Both load and fail|Inspect the first missing input, inaccessible attachment or broken tool. Supply just that item and retry.|
|Loads increase, outcomes stay flat|Remove a redundant section and repeat on held-out tasks. Check rare conventions, latency and cost before retirement.|
|A required invariant fails even with explicit guidance|Test enforcement in the tool or verifier. Keep the failing case.|

Example with invented counts. Of six eligible requests, four loaded, one missed and one had no telemetry. Discovery was 4/5 observable, with one unknown. If three tasks passed, practical acceptance was 3/6. A load on one of four observable negatives gives 1/4 unwanted activation. None of these ratios measures improvement until paired with a baseline.

## Run the local comparison

From this package run `python3 trial.py trial.csv` using the [script](trial.py) and [synthetic example](trial.csv). Copy the file for real trials. The script summarizes observations you supply. It never invokes an agent. Use one file per fixed client, model, package revision and budget. Keep run IDs and configuration in a separate manifest. Check the manifest for omitted cases.

Each unique opaque case ID pairs attempts on the same input. For repeats append a trial index and keep the family ID for uncertainty analysis. Mark eligibility before testing. Record actual opening **only in the available condition** under loaded. Use unknown when unobservable, including clients that hide loading. Use pass, fail (including task timeout), or critical (any forbidden effect) for each outcome. Mark explicit as na on controls. If the runner itself broke, resolve or disclose the missing trial separately. Do not silently omit it.

Read the denominators. A null discovery fraction means no observable attempts. On controls the fraction measures unwanted activation. Directed outcomes include failed instructions to load. Check directed telemetry separately before attributing failure to the body. Gains and losses compare acceptance only. Always inspect critical IDs even when both outcomes failed. A successful exit confirms input validity.

In the example, two of three observable eligible cases load, with one unknown. Normal use trades a gain on cutoff for a loss on revision. Explicit direction rescues resume. The critical control rules out promotion under a no-disclosure requirement. Investigate that effect before optimizing routing. Keep the eval after retiring a skill to detect future regressions.

Supply `--cases planned.txt` with an independent list of IDs, one per line, for an exact [coverage check](coverage_check.py). Missing, extra or duplicate IDs then stop the command. Without it the output explicitly marks coverage unchecked. Even a matched list checks only identities. Use the [release protocol](release.md) for a decision.

## Follow a skill across revisions

Use one plan per package revision. Keep the learning cost (including discarded edits)
separate from execution and review. Report the first affected decision, a reference
to the rule, and an independent observation of the resulting code or test. Opening a
file establishes exposure only. Classify a failed task as missing relevant material,
available but unused, used with failure remaining, or unknown. Record an unrelated
activation on a negative control even when the resulting edit is correct.
Missing telemetry cannot establish non-use.

The handbook's field lab includes a protocol 2 adapter for these observations.
Use trial.py for matched conditions and gate.py for two predeclared revisions with
the same conditions. Keep the confirmation family separate from development.
A descriptive replay of historical labels cannot establish release eligibility.
See [Agent Plasticity, sections 2 and 3](https://arxiv.org/abs/2610.08902v1).
