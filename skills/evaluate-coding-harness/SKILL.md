---
name: evaluate-coding-harness
description: "Compare coding agent interfaces or verify a proposed repair with isolated reproduction, regression checks and a reviewed diff."
---

# evaluate coding harness

## Trigger

Compare coding agent interfaces or verify a proposed repair with isolated reproduction, regression checks and a reviewed diff. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Pin a clean revision in an isolated workspace. Preserve unrelated edits. Reproduce the issue or record why reproduction failed.
2. Change one interface or repair hypothesis at a time. Limit context noise and keep pointers to test evidence.
3. Apply the patch to a clean copy. Run fail-to-pass and pass-to-pass cases, inspect scope and check an independent edge case.
4. For comparisons hold model, tasks and aggregate budget fixed. Include discarded candidates, format errors and unavailable tests.

## Acceptance

Report revision, commands, observed outcomes, diff scope and unresolved limitations. A proposed patch without execution stays unverified.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
