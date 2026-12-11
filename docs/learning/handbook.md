# Learning handbook

## 1. Start with grain

Read the [design](../handoff/technical-design.md). Sketch an order with one
line, two captures and two refunds. A joined result has four combinations.
Write separate aggregates before joining, or stack compatible signed events
as the cash mart does. Check your answer against the [mart SQL](../../warehouse/models/marts).

## 2. Follow a delivery

Read the [source contract](../data_dictionary/source-delivery.md) and generate
seed 42 twice. A seed controls values and canonical JSON Lines controls
bytes. O001 appears in both deliveries. Compare source checksums and trace
O001 through bronze rows and the intermediate winner. Identify why a changed
payload under the same batch ID is a conflict even if only whitespace changes.

## 3. Separate three clocks

The business date drives FX. The event instant drives historical attribution.
The source update timestamp orders source corrections after version.
Find order O002 and explain why a January 1 UTC event uses January 2 INR FX.
Then compare O004 in baseline and combined builds. The late C004 dimension
arrives after the fact but is effective before the fact.

## 4. Reconcile sales and cash

Run [example analytics](../../sql/analytics/commerce_review.sql). Predict
what changes when two fulfilled orders arrive without captures. Compare
combined net sales of 1191.25 USD and net cash of 961.22 USD. Inspect the
FX rounding point and reconcile local cash currency by currency. Discuss why
summing local INR, USD and EUR would be meaningless.

## 5. Operate and benchmark

Follow the [runbook](../runbooks/pipeline.md). Run the bounded backfill,
verify 12 order lines and compare with 14 in live. Read the fault test and
identify the last visible state when a dbt test fails. Run the [benchmark](performance.md),
compare filter pushdown and file pruning, and defend leaving small bronze
batches delivery-partitioned.

## 6. Explain the production trade-offs

Use the [code walkthrough](code-walkthrough.md) and [interview scenarios](../handoff/interview.md).
Describe the extra work for distributed commits, transactional CDC, selective
fact rebuilding and privacy controls. Start with the business decision, draw
the grain and failure boundaries, and give one measurement or test as evidence.
