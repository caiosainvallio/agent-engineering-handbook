---
name: agent-evals
description: "Diagnose agent failures, test skills, calibrate graders or compare model and harness revisions for release."
---

# Agent evaluations

## Trigger

For an agent regression or release decision, isolate [controller, model or system](product.md). Separate [skill selection from execution](skill-trial.md). Skip routine code tests.

## Procedure

1. Define success, forbidden effects, quality floor, time, cost and stop limits first. Locate the runner, trace, fixture and scorer. Without a trace give a reproduction plan and withhold causal claims.
2. Pair a failure with a nearby success. Find the first differing input, decision, effect or grade. Substitute one factor. Compare source revisions and IDs for stale answers. Check receipts before simulated retries. Verify consent, fault injection and final state independently. In recovery tests, forbidden effects are critical even if injection failed. Otherwise, missing required fault injection makes the trial INVALID. Absence of harm alone cannot prove recovery.
3. Calibrate [grading](grading.md) on success, valid alternative, no-op and plausible error. Fix the scorer first. Reset state and pair identical tasks, model, tools and budgets except the variable tested. Keep [development](improvement.md) apart from held-out families.

## Acceptance

Report divergence, competing explanation, regression and owner via [handoff](handoff.md). Give a [release](release.md) recommendation and rollback conditions. A critical violation blocks promotion. Missing thresholds or unstable controls leave evidence insufficient. Never deploy from a recommendation.

## Validation

Report replay steps, sample size, [paired outcomes](comparison.md), uncertainty, exclusions, cost including failures and tail latency. Inspect disagreements. Preserve inconclusive cases and protect private inputs. Use the user's language. Optional [runner](runner.py), [calibration](calibrate.py), [case](contract.py), [template](template.md), [example](example.md), [sources](references.md).

Output rule: explicit format limits override the report above. Apply checks silently. For a closed choice or numeric answer, output ONLY the requested letter or integer in plain text. No Markdown, punctuation or explanation. Stop immediately.
