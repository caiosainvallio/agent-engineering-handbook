# Synthetic request

Evaluate a locale parser fix.

## Issue and baseline

Reproduce day/month reversal on 23/04.

## Intervention

Change parsing for the declared locale only.

## Verification

Check 03/04, another month, leap day and existing ISO behavior.

## Limitations and cost

Record suite status and candidate cost. Withhold acceptance if ISO regresses.

## Validation evidence and remaining uncertainty

Illustrative decision only. Verify the stated checks on project fixtures before adoption.
