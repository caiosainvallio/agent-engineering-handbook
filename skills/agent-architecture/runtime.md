# Design the agent runtime around a falsifiable contract

Start with one user intent, an observable result, one forbidden effect and the simplest fixed workflow. Identify the observation that changes the next action. If all valid inputs follow the same sequence, use ordinary code. If interpretation matters, specify exactly which decisions the model may propose. Give every proposal a typed success, refusal, uncertainty or failure path. Keep authorization, budgets, scope and side effects in trusted code.

For an existing product trace the actual entry point, resolved prompt, tool registry, state transitions, storage and verifier. Distinguish the agent being built from the coding assistant used to build it. For implementation change the relevant runtime boundary, test it against scripted proposals and run a separate behavioral eval when model access is available.

## Example boundary

Run `python3 runtime.py` from the package. The [example](runtime.py) uses a scripted proposer and a local service double. A draft stores a reference to the current authorized revision. The application supplies project and operation ID. A caller may propose read, draft or stop. Extra arguments and out-of-order writes consume budget. After a lost reply, recovery only looks up the matching receipt, even if no model turns remain. An unresolved result goes to review. Test the separate [write adapter](effects.md) if the backend supports safe replay.

The happy path is intentionally simple enough to implement as a fixed workflow. The model seam makes adversarial sequences testable. Add a real model only for a demonstrated variable decision such as selecting among sources or requesting clarification. Keep its output untrusted. A successful state transition cannot establish that a real model chooses well.

## Adapt to production

- Bind identity, request, scope and a stable operation ID outside the model. Validate strict action schemas, version and tool eligibility again at execution. Enforce access on reads, writes, receipt lookup and returned output. Protect the checkpoint itself.
- Persist transition and budget changes across worker loss. Serialize competing owners or use versioned conditional updates. Record pending intent before dispatch. Match receipts to actor, target and full intent digest. Define recovery for a crash before dispatch, stale pending state and concurrent resumes.
- Set tool deadlines, spend and retry limits beyond the example's proposal count. Handle read failures, cancellation and unavailable dependencies explicitly. Keep review terminal until independently resolved. A pending operation still needs reconciliation by an authorized owner after access loss.
- Observe phase, attempt, tool result class, versions, timing and receipt reference with safe identifiers. Validate final effects independently. Test a stale revision, injected extra argument, revoked permission, timeout before and after effect, unknown receipt and exhausted loop. Compare with the fixed workflow on held-out requests.

The latest checkpoint per project and operation wins over stale caller state. A denial is a redacted response and preserves the operation. A turn is reserved before calling the proposer, even on timeout. The example runs in one process. Its fixture has no durable store, concurrency control, real identity, free-text generation or external delivery. Replace those seams explicitly and document the remaining failure modes.
