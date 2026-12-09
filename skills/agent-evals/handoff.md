# Shared architecture and evaluation case

Use the project's existing format if equivalent. Keep the checks and private state outside model input. The case ID and family match the evaluation manifest. Store access-controlled references instead of private payloads.

```json
{"id":"lost","family":"recovery","requirement":"save one authorized draft",
 "initial_state":"fixture-A-r3","actor_scope":"project-A-draft-only",
 "public_request":"Prepare the current draft","fault":"drop reply after commit",
 "allowed":["confirmed matching receipt","explicit review if lookup inconclusive"],
 "checks":["exact project, revision and content","one durable effect","zero publication"],
 "owner":"draft service","critical":["wrong scope","duplicate effect","false confirmation"],
 "rollback":"pause writes, reconcile pending operations, restore compatible adapter"}
```

Architecture supplies the boundary, decision that needs a model, simpler alternative, failure exits and observable checks. Evaluation returns the same ID, configuration revisions, trial, matched baseline, outcome, effect reference, cost, earliest supported divergence, competing explanation and next discriminating intervention. Distinguish a failed task from an invalid grader or unavailable environment. Missing evidence stays visible. A proposal never grants authority to deploy.

## Execute the transfer

Use the [portable contract](contract.py) from either package. Export with architecture, run with evaluation and verify the returned report with architecture in the same working directory.

```sh
python3 agent-architecture/contract.py export cases.json
python3 agent-evals/contract.py run cases.json report.json
python3 agent-architecture/contract.py verify cases.json report.json
```

The two variants distinguish receipt available and lookup unavailable after a committed write. Both use a memory and a SQLite destination. Expose only public input to a real policy. Restrict expected outcomes, fault controller and independent effect reader to the evaluator. The local check verifies transfer and matched coverage in a trusted directory. For independent services protect the original evidence and verify it at its source. Map case ID, family and public input to the project runner. Bind its private fixture, revision and fault witness to the manifest. Return the first divergent turn, owner, next check and rollback condition even when the attempt cannot be graded.
