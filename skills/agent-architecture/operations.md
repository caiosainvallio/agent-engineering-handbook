# Ship a change while preserving in-flight work

Use when designing release, recovery or retirement. Start from one externally observable failure and a named owner. Ask which identities can pause writes, inspect receipts and resume. Map lifecycle separately for request, operation and reviewer. Losing the right to observe cannot erase the service's reconciliation duty.

- For new systems sketch entry, policy, evidence, controller, adapters, authoritative state and independent verifier. Name their trust boundaries. Implement the smallest vertical slice requested. Compare against a fixed workflow before adding workers.
- For an existing service trace the effective versions and locate the owner of each pending effect. Require compatibility or explicitly isolate old tasks. Bind approvals to exact content, version, target, actor and expiry. Explain edits, rejection, cancellation and unknown outcomes in user terms.
- Reserve budget before dispatch. Bound queue depth, concurrency, provider deadlines and total attempts. Back off only on safe transient failures. Expose a read-only fallback and a per-capability stop. Keep model calls outside write locks. Test two owners racing and a delayed response after cancellation.
- Pin a release manifest covering code, effective instructions, policy, tool schema, source/index and evaluator. Compare without real effects in a clean sink. Expand traffic only under predeclared service objectives and intervention limits. Never run shadow writes against the live destination.
- On a critical effect stop new dispatch, preserve minimized evidence, inspect receipts, reconcile each outstanding operation and restore a compatible version. Revoke stale approvals. Verify legitimate work still succeeds before reopening. Retire a version only after draining or migrating its tasks and checking retained data, caches and credentials.

Return an owner, intervention, rollback boundary and executable fault test. Use the [handoff](handoff.md) to give evaluation the same case identity.
