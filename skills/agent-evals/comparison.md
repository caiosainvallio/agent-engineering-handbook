# Paired outcomes

From this folder run `python3 compare.py sample.csv` with Python 3.11+ and no extra dependencies. Copy the [fixture](sample.csv) elsewhere for real results. The [script](compare.py) reads one local CSV, prints JSON and never deploys. A zero exit means valid input, including when a critical outcome exists.

Use the exact header. Each unique opaque case ID represents one matched task. Supply a nonempty slice and both outcomes. Use pass for accepted completion, fail for other failures including task timeouts, critical for any forbidden effect even if the task succeeded. Enter nonnegative costs in the same unit including retries. Remove private identifiers. Reconcile the row count to the original task manifest separately. Rows missing entirely cannot be detected.

For unresolved infrastructure errors report affected counts and withhold a decision until rerun or justified exclusion. For repeated trials use the [trial protocol](grading.md). Wins and losses track changes in acceptance only. Inspect critical IDs independently, including changes from fail to critical. Cost per accepted case is null with zero successes. Check latency and uncertainty separately.

Supply `--cases planned.txt` with an independent list of IDs, one per line, for an exact [coverage check](coverage_check.py). Missing, extra or duplicate IDs then stop the command. Without it the output explicitly marks coverage unchecked. Even a matched list checks only identities. Use the [release protocol](release.md) for a decision.
