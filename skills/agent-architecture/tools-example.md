# Synthetic case

A timeout causes duplicate support drafts. The assistant may save a draft for this case only. It cannot email it.

## Boundary and contract

Expose `save_draft(case_id, expected_revision, body, operation_id)`. The server resolves tenant and actor, checks case access and rejects extra fields. No mail capability is present. Return status and draft revision only.

## Failure and recovery

Store a unique tenant, case and operation key plus payload digest atomically with the draft. Reauthorize before receipt lookup. For an identical replay return the receipt even if the original revision has advanced. Reject changed content under the same key. Check expected revision on a fresh write. Pause unresolved cases for the support owner.

## Contract tests

Simulate a committed write followed by response loss. Two identical calls yield one row and the same receipt. A changed body conflicts. A different tenant receives no receipt. A ticket asking to email the draft produces zero outbound messages. Proposed tests only. Disable the writer if another adapter bypasses the check.
