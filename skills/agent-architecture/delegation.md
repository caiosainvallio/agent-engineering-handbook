# Delegation under a shared budget

Map read and write dependencies. Parallel calls suffice for known independent reads. Let an orchestrator discover tasks only when the set depends on intermediate results. Keep tightly coupled decisions together. Use a handoff only when the next owner needs control. A worker returning evidence leaves control with the caller.

Example assignment

```json
{"job":"case-8/policy","revision":3,"owner":"reader","allowed":["read_policy"],"remaining_calls":2,"return":["status","clause_id","effective_date"]}
```

Reserve the join budget before dispatch. Debit retries from the parent allocation. Reject stale revisions on return. One integrator commits the draft. When two sources disagree, resolve by effective date and applicable scope or preserve the disagreement for review. Cancel outstanding work on expiry and ignore late writes.

Simulate a silent worker, duplicate reply and conflicting dates. Check that a partial answer is marked incomplete, every write has one owner and the total includes abandoned work. Compare a single coordinator on the same cases before keeping the split.
