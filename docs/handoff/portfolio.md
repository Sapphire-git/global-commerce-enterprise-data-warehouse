# Portfolio material

## Resume bullets

- Built a local commerce warehouse portfolio project with Python, DuckDB,
  dbt Core and Parquet, modeling six dimensions, three transaction facts and
  four business marts over deterministic synthetic data.
- Implemented full and incremental ingestion with SHA-256 manifests,
  immutable batch replay, schema validation and row-level quarantine.
- Modeled effective-dated customer and product history with point-in-time
  joins, late-arrival repair, and event-date FX reconciliation across order,
  payment and refund grains.
- Implemented tested local promotion, bounded backfills and failure recovery.
  Benchmarked 600,000 synthetic rows and observed month pruning from 12
  Parquet files to one for the selected query.

## GitHub description

Local enterprise commerce warehouse using Python, DuckDB, dbt and Parquet.
Includes replayable ingestion, dimensional history, financial marts and
fault-tested publication.

Suggested topics are `data-engineering`, `analytics-engineering`, `dbt`,
`duckdb`, `parquet`, `dimensional-modeling`, and `data-warehouse`.

## LinkedIn project description

I built a local commerce warehouse to practice enterprise data engineering
and analytics engineering with deterministic synthetic data. It turns
versioned order, payment and return deliveries into historically accurate
reporting models. I verified FX and financial reconciliations, exercised
late-arrival and fault-recovery cases, and published an offline learning
guide and benchmark method.

## Skills and talking points

Python data contracts, SQL, Git, dbt testing, star schemas, Type 1 and Type 2
history, replay, financial quality checks and query-plan analysis. Lead with
fact grain, show the O004 historical repair, and explain why a failed
candidate should preserve the previous reporting database.
