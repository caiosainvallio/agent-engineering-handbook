# Make tool effects verifiable

## Trigger

Use at the boundary where a model proposal becomes a read, write or disclosure. A general application API change with no agent caller rarely needs this review. For an incident, identify the actual effect and outstanding operations before recommending a retry.

## Procedure

1. Trace one invocation through tool selection, argument decoding, identity resolution, authorization, execution and receipt. Cite the enforcement location. Identify sensitive fields, permitted readers and destinations. Check alternate paths such as shell, adapters, exports and delegated workers.
2. Split preview, commit and external delivery where their authority differs. Define a small action vocabulary, required fields, allowed values, units, revision and typed results. Derive identity and permissions from trusted application state. Validate resource ownership and current authority at execution. Reject unexpected fields.
3. Treat retrieved content and model output as untrusted data. Isolate readers from privileged writers when necessary. Bind any required approval to the exact actor, target, payload digest, revision and expiry. Revalidate on resume. Minimize tool responses and redact logs.
4. Use the [failure matrix](effects.md) for stateful operations. Distinguish refusal, invalid input, definite failure, confirmed success and unknown outcome. Identify who reconciles unresolved effects. Never promise exactly-once execution without backend support.
5. If asked to implement, patch the enforcement point and add local negative tests. For an audit, rank findings by reachable impact, cite the path, describe a minimal fix and name residual risk. Exercise effects with inert fixtures.

## Acceptance

Authorized work still succeeds. Each prohibited path has a check outside model discretion. A timeout cannot silently trigger a second effect or a fabricated success. Specify how to disable the capability and reconcile pending work.

## Validation

Assert stored state, outbound calls and returned fields independently. Include a permitted request, wrong tenant, stale approval, an instruction embedded in a document and lost acknowledgement. Count legitimate refusals separately from needless refusals. Identify untested paths.

See the [focused example](tools-example.md) and [optional record](tools-template.md).

## Reviewing an external skill or MCP integration

Identify what was reviewed by origin, revision and dependencies, including remotely fetched instructions. Separate stable procedure, evolving documentation and mandatory service checks. Bind scope in trusted code before offering a tool. Try an allowed and a denied request with inert data in isolation. Compare advertised calls against observed file changes, child processes, destinations and persistent configuration after restart. Check a less frequent branch when it carries different authority. Mark anything unobserved. Reassess changed dependencies even when SKILL.md is unchanged.
