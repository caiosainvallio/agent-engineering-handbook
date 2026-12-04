---
name: optimize-agent-policy
description: "Select and evaluate prompt, demonstration or weight optimization when an agent has a measured recurring failure."
---

# optimize agent policy

## Trigger

Select and evaluate prompt, demonstration or weight optimization when an agent has a measured recurring failure. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Inspect errors with ideal evidence and a known-good tool result. Fix data or execution failures before tuning policy.
2. Try instruction and example ablations first. Consider MIPROv2 for combinations or GEPA for trace feedback. Require suitable demonstrations for SFT and a stable reward environment for RL.
3. Split by family before tuning. Log all trials, cost and rejected variants. Freeze the chosen policy before opening the holdout.
4. Compare paired outcomes by slice and amortized cost. Check critical regressions, define rollback and report uncertainty.

## Acceptance

No holdout feedback influenced selection. Report the baseline and total search budget. Withhold promotion if evidence is missing.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
