# Change worksheet

Trace one request through old and new implementations. Use only rows that change the decision.

|Boundary|Evidence to return|
|---|---|
|Requirement|User outcome, human baseline, tolerated harm, stop criterion and owner|
|Readers and writers|Actor, delegated scope, public proposal, trusted fields, downstream consumers and readers of old state|
|Transition|Previous version, precondition, operation key, durable mutation, visible message, receipt and recovery owner|
|Threat|One abusive input and one legitimate input. Exercise tool, cache, logs and resume. Record denial without disclosing other scope.|
|Consent|Compare displayed destination and body to approved and executed contents. Decide whether restored permission needs fresh consent.|
|Migration|Reader accepts both formats first. Test interrupted old work, switch new writers, pause, drain and retire old readers.|
|Delegation|Name join owner, shared budget and conflict rule. Compare fixed sequence, concurrent reads and separate decision policies under matched limits.|
|Rollback|Which new effects stop, which receipts remain readable, how to reconcile and what would permit reopening|

For example, a status lookup before the first send preserves approval. After an ambiguous send it checks the original receipt. Test both paths and swap receipts between two operations. A successful recovery includes the observed effect or an assigned investigation. If implementation is requested, put this check next to the actual adapter and return its command.
