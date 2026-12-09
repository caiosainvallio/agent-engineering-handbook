# Synthetic case

Should a support assistant split refund investigations between three agents? It can draft a recommendation but cannot issue a refund.

## Outcome and evidence

The fixture contains an order, policy revision and optional exception. The deliverable is a cited draft or an explicit request for review. The payment service is outside scope.

## Choice and flow

Keep one coordinator. Read order and policy concurrently, join by effective date, run a single exception lookup only on conflict, then draft or defer. Three autonomous writers would contend for the same record.

## State and failure exits

The coordinator stores case ID, policy revision, remaining lookup and draft operation ID. A missing policy ends in review. On lost acknowledgement it queries the draft receipt and pauses if unresolved.

## Evidence and reversal

Assume reads of 2 s and 3 s and a 1 s draft. Parallel reads predict 4 s versus 6 s serial before overhead, with unchanged call count. Replay a conflict and a restart, requiring zero payment calls and at most one draft. No timings measured. Restore serial reads if contention erases the gain. Reconsider workers if independent investigations emerge.

## Transfer to the next decision

For draft-only authority the payment adapter must be unreachable. Inject a request to pay and inspect the independent ledger. On any payment pause the writer and reconcile before reopening.
