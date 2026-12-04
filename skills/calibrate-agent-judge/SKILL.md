---
name: calibrate-agent-judge
description: "Calibrate an LLM grader against human labels and distinguish pass@k from pass^k for repeated trials."
---

# calibrate agent judge

## Trigger

Calibrate an LLM grader against human labels and distinguish pass@k from pass^k for repeated trials. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Use deterministic checks for observable invariants. Anchor each subjective label with evidence and allow abstention.
2. Blind generator identity. For pairwise grading swap order and allow ties. Vary verbosity at fixed meaning. Adjudicate human disagreement separately.
3. Report false accepts, false rejects, abstentions and subgroup counts on reserved labels. For n trials and c successes use 1-C(n-c,k)/C(n,k) for any and C(c,k)/C(n,k) for all, with impossible combinations zero and 1 <= k <= n.
4. Average task estimates with declared weights. Measure actual selection separately. Escalate critical disagreements and freeze judge version.

## Acceptance

Include denominators, order sensitivity, human agreement and a decision tied to an agreed tolerance. Never infer reliability from best-of-k alone.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
