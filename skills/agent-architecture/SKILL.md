---
name: agent-architecture
description: "Design or simplify an AI agent system. Use for workflow versus autonomy, delegation, agent runtime design, state transitions, recovery, RAG and memory design, or tool contracts, MCP permissions and safe retries. Deliver an architecture decision and a testable change."
---

# Design the smallest viable agent system

## Trigger

Use when the deliverable is a design, a targeted implementation or a review of an agent boundary. For an unexplained regression or release comparison, start with a failing fixture and evaluation instead. Skip ordinary work merely performed by an agent.

Start with the product behavior or engineering decision requested. Keep the deployed agent distinct from the assistant used to build it. Read only the relevant guide.

- For analytical investigations, use [time, grain and evidence](analytics.md). Require an independently recomputed number and a restricted-scope control.
- For a change across boundaries use the [decision record and migration example](design.md).
- For the agent product itself, use [runtime contracts](runtime.md) when designing the model loop, state transitions or controller tests. Identify the variable decision, trusted enforcement and independent verifier.
- For deployment, interruptions, migration or retirement, use [operations](operations.md). Pass acceptance cases to evaluation through the [shared contract](handoff.md).
- For handoffs between clients, recovery choices or agent-assisted migrations, use [resume and verify](resume.md). Return the smallest safe checkpoint and a replay test.
- For file-based context maps (ICM), context windows, RAG or memory boundaries, follow [context design](context.md). Return the evidence path, scope and replay.
- For tool selection, permissions, injection risk or uncertain writes, follow [tool contracts](tools.md). Return enforcement points and failure tests.
- For orchestration and ownership, use the procedure below. Combine paths only where a concrete dependency crosses boundaries.

For a new system identify user value, error cost, authority, latency target and a reason to stop automating. When asked to build, implement one end-to-end path with a replaceable policy and an independent effect check. For an existing project follow one request through actual code and tests. Cite paths and symbols. For a proposal flag assumptions and the smallest experiment that could invalidate them. Match the requested scope. Use the team's existing decision format or reply inline. No extra document is required.

## Procedure

1. Trace a real request from entry point to observable completion. Identify the decision that cannot be made ahead of time. Cite the handler, state store and failing trace where available. For a new project, sketch one representative input and the permitted final state.
2. Compare the current or simplest credible design to one alternative. Keep deterministic transforms in code. Use a fixed chain for known dependencies, routing for separable classes and parallel reads for independent inputs. If an observation changes the next action, confine a ReAct loop to that step. A planned graph works when dependencies are predictable. CodeAct changes the action interface and requires isolated execution. A reviewer loop needs actionable feedback and a stop rule.
3. Draw the path including failure exits. Assign each transition an owner, durable inputs, permitted effects and a recovery point. Bound calls, time and spend across retries. After an uncertain write, reconcile the receipt before resuming. For delegation, consult [worker contracts](delegation.md).
4. Estimate serial time along the longest dependency path including queues and joins. Sum spend across **all** branches, retries and failed tasks. Measure end-to-end tail latency on replay. Record quality and cost per accepted task with their denominators.
5. For a review, return a short decision with a rejected alternative and the observation that would reverse it. For implementation, change the smallest relevant path in the existing framework, add a regression and describe how to restore the baseline. Avoid adding infrastructure solely for the example.

For an existing implementation identify consumers and in-flight versions. Exercise the previous data shape, migration and rollback. For material risk use the [transition and threat worksheet](boundaries.md). When implementing, deliver a runnable acceptance case for evaluation using the project format or [portable contract](contract.py). Include failure injection and its witness. Never expose private checks as model inputs.

## Acceptance

A teammate can trace normal completion, abstention and restart. Each effect has one accountable writer. Additional autonomy has a measurable purpose, an exit and a fallback. Label unmeasured gains as hypotheses.

## Validation

Use local fixtures for a routine case, one ambiguous case and, for writes, a crash after an effect but before acknowledgement. Compare the same inputs and budgets. Check final state and duplicate effects independently of the agent's account. Report missing traces or limits that prevent choosing a winner.

Use the [template](template.md) when useful. Adapt the [worked example](example.md) to the project. Cite [background sources](references.md) only as needed. Reply in the user’s language. Distinguish observations, assumptions and checks still to run.
