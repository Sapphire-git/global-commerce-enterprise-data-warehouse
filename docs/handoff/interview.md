# Interview preparation

| Level | Scenario | Answer grounded in this project |
|---|---|---|
| Foundation | Why separate bronze and silver? | Bronze records accepted payloads and physical provenance. Silver applies types and chooses winners at the source business grain. This lets retained input explain changed reports. |
| Foundation | How would you fix the many-to-many join between payment attempts and refunds? | Keep them at native grain, then aggregate by the report key. In the cash mart, UNION ALL stacks typed monetary movements before a single aggregation. |
| Intermediate | How does a corrected order become visible? | The same order and line under a higher version wins in the intermediate model; the raw occurrence is retained. Replaying the same batch is handled separately using its SHA-256. |
| Intermediate | Which date selects FX for a refund? | Its own local business date and currency select the quote. The original order supplies historical analytical attribution. |
| Senior | A customer arrives after the order. How do you preserve history? | Resolve to UNKNOWN initially, retain the natural key and event time, then rebuild against half-open intervals. On selective rebuild, identify all matching facts in the affected validity range. |
| Senior | A missing quote breaks a financial check. What do consumers see? | The candidate fails the dbt build. The live database retains the previous tested result. Preserve the bronze delivery and submit a higher source version or the missing reference. |
| Senior | Is dbt incremental staging equivalent to CDC? | Our opt-in model antijoins immutable batch ID and source line. Source delivery is simulated. There are no database log offsets, deletes or log-based CDC guarantees. |
| Lead | What would change on an MPP warehouse? | Source files remain partitioned and audited, but publication needs the platform's transactional metadata, workloads need cost and concurrency controls, and selective rebuilds need impact tracking. Benchmark transfer, shuffle and query execution independently. |
| Lead | How would you choose a Parquet partition key? | Match a frequent selective filter and constrain partition cardinality. The benchmark pruned 11 of 12 month files but measured warm local reads. Compare layout on actual filters, file sizes and storage behavior before changing bronze. |
| Lead | Why can tested sales and cash disagree? | Order and payment event timing and rounding differ. The fixture has 230 USD of additional net sales without captured payments. Reconcile the measures to their own source obligations. |
