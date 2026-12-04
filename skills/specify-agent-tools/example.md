# Synthetic request

Specify a draft saver.

## Capability and schema

save_draft requires case, revision and operation ID.

## Authority and effects

Only the current case can change. Publishing is separate.

## Failure semantics

Look up the operation after a timeout. Reject conflicting reuse.

## Contract tests

Simulate reply loss and assert exactly one stored revision.

## Validation evidence and remaining uncertainty

Illustrative decision only. Verify the stated checks on project fixtures before adoption.
