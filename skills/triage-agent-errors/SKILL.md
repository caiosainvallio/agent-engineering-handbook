---
name: triage-agent-errors
description: "Turn plateauing prototypes or production failures into prioritized experiments and regression cases."
---

# triage agent errors

## Trigger

Turn plateauing prototypes or production failures into prioritized experiments and regression cases. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Sample representative successes and failures. Record version, intended effect and observed state with minimized evidence.
2. Locate the first divergence in intent, retrieval, context, tool execution or reporting. Separate facts from hypotheses and ask domain experts about ambiguous preferences.
3. Prioritize impact alongside frequency. Replay one controlled substitution to test the suspected cause.
4. Assign an owner, acceptance criterion and rollback. Add confirmed failures to regression coverage and monitor a fresh sample.

## Acceptance

Every proposed fix points to evidence and a falsifiable test. High-impact effects receive explicit disposition. Unmeasured improvements remain hypotheses.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
