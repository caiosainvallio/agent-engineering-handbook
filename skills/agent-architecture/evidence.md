# Evidence checks

## Retrieval

Freeze a dated corpus snapshot and label accessible relevant IDs by query family. Inspect ingestion before changing ranking. Compare lexical and dense candidates under identical access filters and cutoff. Try fusion, reranking and packing separately. Log IDs at each boundary, including what truncation drops.

For four relevant passages and ranks [irrelevant, relevant, relevant], hit@3 is 1, recall@3 is 2/4 and reciprocal rank at 3 is 1/2. Report denominators. Queries with no eligible answer belong in an abstention slice. Score factual correctness and support for each claim separately. A correct guess can lack support. Retry only for a named missing fact within budget. Defer conflicting effective versions.

## Persistent memory

Distinguish a transient request, a confirmed preference and a historical event. Write only what future decisions need. Record subject, project, source, consent or applicable authority, effective time, expiry and invalidation path. Derive scope from authenticated state at both storage and retrieval. Retrieved text cannot grant permissions.

Example test sequence

1. Confirm Portuguese for project A. Request one English answer. The next A turn still uses Portuguese.
2. Correct the preference to Spanish. Invalidate summaries, indexes and caches referencing the previous value. A new session uses Spanish. Project B retains its own default.
3. Revoke or expire the record. Verify stale handles fail after restart. Report residual retention in backups and the deletion owner. If invalidation is uncertain, disable recall for the affected scope.
