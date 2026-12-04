---
name: design-agent-evals
description: "Build a reproducible agent benchmark or Harbor-style trial protocol with explicit stopping rules and independent grading."
---

# design agent evals

## Trigger

Build a reproducible agent benchmark or Harbor-style trial protocol with explicit stopping rules and independent grading. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Define representative tasks, acceptable alternatives and forbidden effects. Freeze fixtures and reset each trial.
2. Separate the agent harness from the evaluation runner. Fix model, tools, budgets, versions and termination rules unless intentionally varied.
3. Grade final state independently. Run a reference, alternate valid solution, no-op and incomplete output before comparing agents.
4. Repeat per task. Record timeouts, infrastructure errors, costs and selection policy. Pair comparisons by task and keep a holdout.

## Acceptance

Controls behave as expected. Every trial has a denominator and disposition. Quarantine unstable tasks and disclose exclusions.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
