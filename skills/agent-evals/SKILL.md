---
name: agent-evals
description: "Investigate AI agent failures, build regression evals, calibrate graders or compare a candidate with a baseline before release. Use for trace triage, benchmark design, data quality and measured optimization. Deliver a reproducible test and a decision with uncertainty."
---

# Turn a failure into a release decision

## Trigger

Use for observed misbehavior, an unreliable grader or a proposed change that needs evidence. For a design question with no measured failure, a small acceptance fixture may suffice. Skip general code reviews and ordinary test runs unrelated to agent behavior.

## Procedure

1. Start with the actual decision. Find the relevant runner, fixture, trace and scorer. State what success changes in the environment, which effects are forbidden and what evidence is missing. Keep private payloads out of reports. If there is no trace, produce a minimal reproduction plan and withhold causal claims.
2. **For diagnosis**, pair a failure with a nearby success. Locate the first divergent observation, decision, tool effect or grading step. Substitute one known-good input at a time. For a stale answer compare source revision, retrieved IDs, packed turns and final claims. For a duplicate write inspect receipts before replay in a fake backend. Separate severity from frequency. A single unauthorized effect can outweigh common wording errors.
3. **For a benchmark**, freeze starting state, model, tools, budgets and stop rules. Reset between trials. Grade final state independently. Run a known success, an alternate valid path, a no-op and a plausible wrong result. Fix a broken scorer before judging the agent. See [judges, repeated trials and coding environments](grading.md) only if applicable.
4. **For improvement**, turn the failure into a regression fixture. Vary one factor against the baseline. Keep debugging cases apart from held-out task families. For training data or tuning consult [data and policy experiments](improvement.md). If implementation is requested, add the fixture to the existing suite and run the narrowest relevant checks.
5. **For release**, agree on critical invariants, quality floor, cost and latency limits before comparison. Pair identical tasks, show wins and losses by slice, include failed attempts in spend and state exclusions. Report sample size and uncertainty. The optional [paired comparison](comparison.md) runs locally on one outcome per case per version. It supplies descriptive counts only.

## Acceptance

Return the earliest supported failure, a competing explanation, a reproducible check and the smallest next intervention. For a decision, recommend promote, hold or insufficient evidence against the project's criteria. Include rollback conditions. Averages cannot waive a critical violation. A recommendation grants no deployment authority.

## Validation

Check that the fixture distinguishes the original failure from a valid alternative. Inspect at least one disagreement when available. Missing trials, unstable controls or absent thresholds must remain visible. Report the command or exact replay steps, actual results and what would change the decision.

Use the [template](template.md) when useful. Adapt the [worked example](example.md) to the project. Cite [background sources](references.md) only as needed. Reply in the user’s language. Distinguish observations, assumptions and checks still to run.
