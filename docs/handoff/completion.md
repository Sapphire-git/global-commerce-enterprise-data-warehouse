# Project completion report

[Public repository and development history](https://github.com/Sapphire-git/global-commerce-enterprise-data-warehouse).
The local release includes deterministic sources, immutable bronze, dbt
staging and deduplication, effective-dated dimensions, transaction facts,
four analytical marts, and an audited local build with bounded backfill.
The [development log](../../DEVELOPMENT_LOG.md) records the sequenced work.

| Deliverable | Artifact |
|---|---|
| A. Technical design | [Technical design](technical-design.md) |
| B. Learning handbook | [Learning handbook](../learning/handbook.md) |
| C. End-to-end walkthrough | [Code walkthrough](../learning/code-walkthrough.md) |
| D. Offline interactive guide | [HTML guide](../learning/guide.html) |
| E. Operations | [Pipeline runbook](../runbooks/pipeline.md) |
| F. Interview prep | [Interview scenarios](interview.md) |
| G. Project presentation | [Presentation guide](presentation.md) |
| H. Portfolio | [Portfolio material](portfolio.md) |
| I. Final audit | [Validation, performance and known gaps](validation.md) |
| J. Completion report | This document |

## Suggested study sequence

1. Read the technical design and draw each fact grain.
2. Generate and ingest seed 42. Inspect manifests and replay one batch.
3. Trace O004 across both builds and validate customer and product history.
4. Run the analytics queries and reconcile USD net sales to captured cash.
5. Explain missing-FX recovery, then reproduce the Parquet benchmark.
6. Rehearse the two-minute presentation and the senior interview scenarios.
