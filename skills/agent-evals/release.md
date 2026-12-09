# From independent observations to a release review

For a product comparison, agree on a case contract with architecture before looking at outcomes. Use the [handoff](handoff.md). Freeze the manifest separately from the runner and restrict who may change the grader. Never reconstruct expected coverage from completed runs.

Run `python3 gate.py manifest.json results.json` using the [paired evidence check](gate.py). It requires Python 3.11+ and no services. The abbreviated inputs below document the historical label format. For a current runnable pair use the offline example further down. A real suite needs varied, held-out families.

```json
{"versions":{"base":"v1","candidate":"v2"},"repeat":1,"minimum":1,
 "cases":[{"id":"lost","family":"recovery"}]}
```

```json
[{"case":"lost","trial":0,"side":"base","version":"v1","outcome":"fail"},
 {"case":"lost","trial":0,"side":"candidate","version":"v2","outcome":"pass"}]
```

Each case must occur for both versions at every zero-based repetition. Use pass, fail, critical, infra or grader. A task exceeding its own budget is a failure. A broken environment or invalid verifier makes evidence incomplete. Inspect critical effects in both versions even when acceptance did not change. A baseline with a critical finding needs remediation even if the candidate fixes it.

Exit 2 means invalid input. Exit 1 means hold or insufficient evidence. Exit 0 means eligible for human review under this illustrative policy. Every pair must be present and usable, no candidate critical effect is allowed, candidate acceptance must meet the declared minimum and baseline, and no family mean may regress. A single critical effect takes precedence over missing evidence. The report still lists gaps. No command deploys. Check cost, latency, authorization and rollback separately. Adapt policy before collecting evidence if project criteria differ.

The descriptive interval resamples whole families, preserves paired attempts and weights families equally. Overall acceptance weights attempts equally. A single family has no interval. Very few families, selected regressions and deterministic duplicates give poor population evidence, even with zero interval width.

For subjective claims have a second reviewer independently label positives, plausible negatives and abstentions. For example, accepting 2 of 20 known negatives and rejecting 3 of 30 positives gives 10% in each direction. Inspect those five errors and their severity. Freeze the revised rubric and measure on separate material. Keep calibration cases out of the release sample.

For implementation, connect the project's runner to the manifest. Reset state for each attempt, pass only the public input, read the final effect from a separate authority, grade it, then append the attempt even on failure. Record trace reference, release, rubric, cost and intervention count. Submit the first divergent pair and the rollback condition to the runtime owner. The handbook reference application includes a complete local runner.

## Collect the labels

From this package run the [offline example](runner.py) in a fresh directory.

```sh
python3 runner.py paired-01
python3 gate.py paired-01/manifest.json paired-01/results.json
```

Both policies claim success. Independent inspection finds two writes on the old path and one on the candidate. The report flags both critical baseline attempts. The candidate is eligible for review in this toy policy. Investigate existing exposure separately. The one-family example cannot establish transfer.

For your project call `collect(output, manifest, fixtures, reset, act, observe, judge)`. Supply case IDs mapped to initial, public and expected data. Pin grader and fixture revisions, effective system versions and thresholds. Reset creates a fresh destination. Act receives only its handle, version and public request. Observe reads authoritative effects even after an exception. Judge compares the independent expectation, effects and returned claim. Return a task timeout as a graded failure when the environment worked. Unexpected agent exceptions are recorded as infrastructure uncertainty unless the observed effect is critical. Inspect and classify those exceptions before a new run. Never drop exclusions. A stopped run retains its partial log and original manifest.

The functions share a process for teaching. In real evaluations isolate agent credentials and filesystem from the verifier. Limit wall time and resources externally. Keep the manifest immutable, reconcile any ambiguous effects and attach reviewed reasons for exclusions to a new version of the evidence.

## Current evidence protocol

The tiny JSON pair above illustrates historical labels only. Default review requires protocol 2. Start from runner.py. Pin grader, fixture, runner and versions. Keep an immutable external copy of the manifest and log. Each row binds the manifest and record through seal(). For a passing row require a reached scenario and digest of independent observation. Declare case-specific writes, fault and preview requirements in the manifest when applicable. A declared limits map such as {"elapsed_ms":5000} blocks candidate breaches. A missing measure prevents eligibility. Hashes detect drift against trusted originals. They cannot authenticate a dishonest producer. Check raw evidence outside the writable agent context. Historical mode recomputes the old summary and always exits 1.

For a healthy environment raise TaskFailure for a bounded agent failure. Distinguish it from an unavailable observer or invalid grader. Preserve critical effects on exceptions. Resume collection only against the original manifest, clean fixtures and missing keys. Keep aborted or excluded attempts in an append-only audit record.

For subjective labels, start with [synthetic rows](calibration.csv) and run [calibrate.py](calibrate.py) on that CSV. Two independent reviewers label blinded items before adjudication. Keep unresolved and abstained items visible. Include plausible errors and valid alternative paths. Freeze the rubric and retest on separate families. Report per-attempt acceptance and the fraction of tasks that pass every repetition. Count failed spend and human review. Sample successes and abandonments in production as well as incidents.

For interrupted collection use `collect(..., resume=True)` only after reconciling any operation that may have completed before its log entry. Resume verifies the original manifest and sealed rows, preserves completed outcomes and rejects an existing final report. To bridge a portable transfer report into paired evidence run [the converter](from_contract.py) after verifying both adapters. Treat the observations as restricted. The conversion compares adapters on synthetic recovery contracts and cannot justify a production rollout.

```sh
python3 from_contract.py cases.json report.json paired-transfer
python3 gate.py paired-transfer/manifest.json paired-transfer/results.json
```
