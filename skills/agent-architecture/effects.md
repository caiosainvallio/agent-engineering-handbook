# Recovery matrix

|Observation|Allowed next step|Assertion in a fake backend|
|---|---|---|
|Malformed arguments or revoked access|Reject before effects. Reveal only permitted error detail.|Zero writes and no cross-scope existence signal.|
|Definitely failed before dispatch|Retry a transient error within deadline and attempt budget after checking authority.|Bounded attempts and one logical operation ID.|
|Committed, response lost|Reconcile by stable operation ID. Reuse the same key only under a documented deduplication guarantee.|Concurrent duplicates and late replies converge on the same receipt.|
|Remote status unknown and no deduplication|Pause, surface uncertainty and assign reconciliation. A local log alone cannot prove remote state.|No second dispatch and no success claim.|
|Partial batch|Reconcile per item. Compensate only if supported and authorized.|Confirmed items stay complete. Unknown items remain visible.|

For local effects enforce uniqueness in storage across concurrent workers. Record the payload fingerprint with the effect in one transaction. For remote services account for key expiry, retry windows and crashes between dispatch and receipt persistence. Serialize conflicting writes or use conditional updates. Retry counters survive restart.

For disclosure tests, use synthetic markers in documents. Inspect outbound payloads, logs and cached summaries. A valid action name can still carry data to the wrong destination. A tool description is guidance for selection. The executor must enforce policy.

## Exercise an idempotent local writer

Run `python3 replay.py` in this package for the synthetic demonstration. For a project test import `check_replay` from [replay.py](replay.py) with Python 3.11+. Supply a fresh isolated adapter without live credentials. Map the synthetic actors to distinct authenticated sessions outside the model input. Normalize equivalent project statuses in the adapter. The snapshot must expose every durable business effect, including duplicates, as immutable values. Do not deduplicate in the test adapter. The default expected effect is ((resource, key), payload). For a different snapshot representation supply expected_effect(request), an independent function returning one expected item. Never derive it from the observed write.

The check discards the first response and verifies stable replay, payload conflict and denial. It assumes a backend that supports returning a receipt on replay. For systems that must pause on uncertainty, test the pause and absence of a second dispatch separately. Add project tests for concurrent requests, process restart, receipt authenticity and expiry. The demonstration proves nothing about a live integration.

For receipt binding pass `read_receipt` to check_replay. It independently resolves a receipt to the same canonical shape as expected_effect. Swap two receipts and require rejection. Without this callback the return explicitly marks receipt_verified false. A constant receipt can be stable yet unrelated to the write.
