# Technical design

The fictional commerce business needs separate operational sales, payment cash
and refund metrics across markets. The transactional sources deliver mutable
business records. The warehouse reads immutable versions of those records and
uses analytical tables for joins, history and repeated reporting.

- [Layer boundaries and architecture](../architecture/data-flow.md)
- [Source keys, temporal fields and delivery contract](../data_dictionary/source-delivery.md)
- [Dimensional grains, history and lineage](../architecture/model-grain.md)
- [Metric rules and mart dependencies](../data_dictionary/metrics.md)
- [Operations and recovery](../runbooks/pipeline.md)
- [Performance method and evidence](../learning/performance.md)

```mermaid
flowchart TD
    B[Bronze entity Parquet] --> S[Typed staging]
    S --> I[Latest source versions]
    I --> D[Conformed dimensions]
    I --> F[Transactional facts]
    D --> F
    F --> M[Sales, finance, customer and product marts]
    M --> V[Reconciliation and candidate promotion]
```

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDER_LINE : attributes
    DIM_PRODUCT ||--o{ FACT_ORDER_LINE : attributes
    DIM_DATE ||--o{ FACT_ORDER_LINE : dates
    DIM_GEOGRAPHY ||--o{ FACT_ORDER_LINE : markets
    DIM_CURRENCY ||--o{ FACT_ORDER_LINE : denominates
    DIM_SALES_CHANNEL ||--o{ FACT_ORDER_LINE : channels
    FACT_ORDER_LINE ||--o{ FACT_RETURN_LINE : attributes
```

The payment fact links by degenerate order ID and can have multiple attempts
per order. A line-level join would duplicate order-level payments for
multi-line orders. Fact attributes, relationships and rounding ownership
are documented in the dimensional and metric references.

## Architectural decisions

| Problem and constraint | Alternatives | Decision and consequence |
|---|---|---|
| Local reproducible SQL and Parquet analysis | SQLite, DuckDB, hosted MPP | DuckDB provides local analytical execution and direct columnar scans. One managed writer limits concurrency. |
| Business-facing reporting across source grains | Inmon 3NF, Data Vault, snowflake dimensions, Kimball star | Kimball keeps fact grains and conformed dimensions explicit. Inmon normalizes enterprise integration, Data Vault emphasizes auditable integration through hubs and satellites, and snowflaking normalizes dimension hierarchies at the cost of more joins. |
| Preserve effective history despite reordered arrival | Type 1 only, dbt snapshots, effective intervals | Keep effective intervals for customer segment and product category. Apply delivered display name as Type 1. Source-effective history supports late changes that periodic snapshots could miss. |
| Stable version identification | Sequence keys, natural keys alone, deterministic hash | Hash the natural ID plus UTC effective start. Restore the same key on replay. A future multisource model must add source identity. |
| Recover changes cheaply and test before visibility | In-place writes, affected-key rebuild, candidate rebuild | Immutable bronze plus candidate rebuild keeps late corrections straightforward. At scale, apply affected-key invalidation for fact and mart recomputation. |
| Read selective analytical columns | CSV, JSON Lines, Parquet | JSON Lines preserves delivery fidelity. Bronze Parquet adds typed metadata and efficient analytical reads. Partition bronze by delivery; event-month partitioning is benchmarked on a separate fixture. |
| Assign quality ownership | Reject everything at source, allow errors in reports, layered checks | Bronze catches row-shape failures and retains original bytes. dbt checks cross-entity rules and reconciles money before promotion. |

Ownership in an enterprise setting would place delivery contracts with
source-system owners, pipeline and quarantine with data engineering, and
metric definitions with Finance and Analytics. Use synthetic inputs here.
Real customer identifiers and quarantine payloads need restricted access,
retention policies and controlled audit visibility.

## Cloud equivalence

Local Parquet could move to controlled object storage with durable object
versions. Instead of filesystem rename semantics, atomically publish a
catalog or manifest pointer using the target system's concurrency controls.
DuckDB runs in one local process. BigQuery, Snowflake, Redshift and Fabric
Warehouse distribute work, support multi-user access and introduce platform
security, concurrency and cost responsibilities. Pricing differs across
scan/slot usage, credits, compute capacity and workload configurations.
Use orchestration through Airflow or Composer to coordinate tasks, retries,
service identities and alerts. Keep dbt model semantics and tests, then
revalidate adapter SQL, incremental strategies, date types and cost on the
chosen engine. This comparison is documentation only.
