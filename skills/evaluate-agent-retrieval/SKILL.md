---
name: evaluate-agent-retrieval
description: "Diagnose unsupported RAG answers and compare indexing, ranking or bounded search changes on labelled queries."
---

# evaluate agent retrieval

## Trigger

Diagnose unsupported RAG answers and compare indexing, ranking or bounded search changes on labelled queries. Use the requested scope and available evidence. If execution is unavailable, label the output as a proposal.

## Procedure

1. Freeze corpus versions, access scope and query families. Label relevant passages, including unanswerable cases.
2. Contrast lexical and dense top-k under identical filters. Add rank fusion or reranking separately. Inspect losses at ingestion, candidate selection and truncation.
3. Report hit, recall and reciprocal rank at a declared cutoff. Score support per claim and correctness separately. Repeat generation with ideal passages.
4. Allow another search only for a stated missing fact within budget. Abstain on unresolved version conflicts.

## Acceptance

Report denominators and the policy for queries with zero relevant items. Show at least one failure traced to a stage and one abstention check.

Return the filled [decision record](template.md) in the user's language. Mark unsupported fields unknown and separate observed results from proposed checks. Do not expand permissions to complete a check.

## Validation

Compare the result to the acceptance criteria above. Record a passing case, a counterexample, what was actually checked and remaining uncertainty. Use the [worked example](example.md) for scope and the [sources](references.md) for background.
