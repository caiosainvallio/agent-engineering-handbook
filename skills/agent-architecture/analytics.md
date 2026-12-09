# Evidence for an analytical agent

Start from one answer that a reviewer can recompute. Identify the metric owner or authoritative definition, unit, grain, population, denominator, join keys and expected cardinality where relevant. Specify whether the question asks for current knowledge or what was knowable at a cutoff. Distinguish event time, availability time and later revisions. Clarify material ambiguity before presenting a single number.

Give the agent a small authorized map of definitions and source handles. Keep exact joins, filters and arithmetic in a reproducible query or function. Check counts before and after joins. Preserve a link from each claim to supporting records, transformation revision and limitations. When sources conflict, retain both scopes. For a synthesis, check coverage against the required source set before aggregating. Missing evidence may justify a partial answer.

## Historical replay fixture

For one period, each row replaces the previous total for its area. All dates below are availability dates in the same timezone.

|Area|Available|Total|
|---|---|---|
|North|May 2|10|
|South|May 3|7|
|North|May 9|14|

At the end of May 5 expect 17. At the end of May 10 expect 21. Filter availability first, then select the latest eligible revision per area. Resolve ties by an authoritative revision key or flag ambiguity. Summing revisions gives 31. Selecting the latest globally before filtering can drop North. Incremental event feeds require different logic.

Repeat after compaction with rows shuffled, a duplicate dimension key and a caller who lost access to North. Reject inflated joins. With only South visible, do not present 7 as the complete total or disclose restricted evidence. A missing availability history prevents a defensible historical replay.

## Resume contract

Persist the question, cutoff and timezone, authorized source versions, transformation reference, checks, unresolved conflicts and next safe read. Store references under appropriate access controls. Recheck current access on resume, including derived caches. If a pinned snapshot is gone, label the replay incomplete. For a current answer, refresh changed inputs and invalidate dependent claims. Keep a separate receipt for external writes.

## Choose evidence by the question

- A lookup needs an authorized source and effective version. An aggregate needs an expected set, stable entity keys, units and a rule for missing members. Inspect allowed categorical values before interpreting an empty result as zero. Check both unmatched keys and row multiplication.
- For an as-of tool, bind the requested cutoff in trusted state. Return typed coverage, evidence handles and version. Verify that appending a later correction leaves the earlier answer unchanged. Test the adapter separately from the agent’s interpretation.
- For a review, distinguish independent evidence from multiple reports of one study. Track claim, passage, source version, dependencies and applicability. Mark whether sources independently suffice or jointly support the claim. Remove one source and recompute, narrow or withdraw dependent statements. Recheck retention policy even if support remains.
- If retrieval loses a relation, try explicit keys, document hierarchy or a small relationship map before a new datastore. Test a paraphrase, an alias change and a missing member. Score evidence coverage separately from extraction and computation. For memory, compare no recall, normal recall and a manually supplied correct passage under matched budgets. Inspect packing and use if even the supplied passage fails.
