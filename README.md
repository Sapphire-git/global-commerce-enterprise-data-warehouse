# Global Commerce Enterprise Data Warehouse

A local portfolio project for a fictional multinational retailer. Finance needs weekly sales and refunds in a reporting currency. Sales needs country, channel and product performance. Customer Analytics needs repeat purchasing and historical segment analysis.

## Architecture

The warehouse turns a retailer’s order, payment and return events into reporting tables for Sales, Finance and Customer Analytics. The full pipeline runs locally with Python, Parquet, dbt Core and DuckDB. Seeded synthetic deliveries make the results reproducible with zero additional service costs.

```mermaid
flowchart TD
    S["Sources · Seeded baseline and change batches"] --> B["Bronze · Validate and store immutable Parquet"]
    B -->|"Invalid rows"| Q["Quarantine · Original record and reason"]
    B -->|"Accepted rows"| C["Silver · Type, normalize and deduplicate"]
    C --> G["Gold · Transaction facts and historical dimensions"]
    G --> M["Marts · Sales, Finance, Customer and Product"]
    M --> V{"dbt quality and reconciliation checks pass?"}
    V -->|"Yes"| P["Publish validated DuckDB warehouse"]
    V -->|"No"| F["Keep previous warehouse and record failure"]

    classDef source fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    classDef transform fill:#ede9fe,stroke:#6d28d9,color:#3b0764
    classDef quality fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef output fill:#dcfce7,stroke:#15803d,color:#14532d
    class S source
    class B,C,G,M transform
    class Q,V,F quality
    class P output
```

| Layer | What it does |
| --- | --- |
| **Sources** | Python generates baseline and incremental deliveries for orders, payments, returns, customers, products and exchange rates. The change batch exercises corrections and late-arriving records. |
| **Bronze** | Validates each delivery, records counts and checksums, and stores accepted rows as immutable Parquet. Checksums allow safe replay of identical deliveries and detect conflicting replays. |
| **Silver** | dbt standardizes types and timestamps, preserves source keys and selects the latest version of each source record. |
| **Gold** | A Kimball star schema keeps order lines, payment attempts and return lines at their own grains. Customer and product attributes are joined as of the transaction date so historical reporting reflects the effective segment or category. |
| **Publish** | The Python runner builds a separate DuckDB candidate, runs dbt tests and financial reconciliation, then replaces the published warehouse after validation. A bounded backfill writes a separate database, and audit logs record each run. |

### What the marts answer

| Mart | Business question | Reporting grain |
| --- | --- | --- |
| **Sales** | How do net sales, order volume and average order value vary across markets and channels? | Month × market × channel × currency |
| **Finance** | How much cash did we capture after refunds, and how often did payment attempts succeed? | Month × currency |
| **Customer** | Which customers buy again, and what is their lifetime revenue? | Customer |
| **Product** | Which products sell the most units, and what share of fulfilled lines have a posted return? | Product |

Sales and cash use different source events. Sales comes from fulfilled order lines, discounts and posted refunds. Cash comes from captured payments and posted refunds. USD reporting uses each event’s own business-date exchange rate, and the audit reconciles each total to its source events.

See the [technical design](docs/handoff/technical-design.md) for the star schema and trade-offs, the [metric definitions](docs/data_dictionary/metrics.md) for calculation rules, and the [pipeline runbook](docs/runbooks/pipeline.md) for replay, backfill and recovery.

## Local setup

Use Python 3.12. Create a virtual environment with `python -m venv .venv`,
activate it for your shell and run `python -m pip install -r requirements.txt`.
The project pins direct dependencies and uses dbt Core and its DuckDB adapter
from the same minor release series.

From the repository root, run `python -m src.generators.sources` to write
the synthetic delivery to `data/generated/`. Run `python -m pytest -q`
to check the source fixtures.

## Bronze ingestion

After generating the source files, run these commands from the repository root:

```sh
python -m src.ingestion.bronze data/generated/001-full
python -m src.ingestion.bronze data/generated/002-incremental
python -m pytest -q
```

Read the [bronze runbook](docs/runbooks/bronze.md) for the committed directory
layout, quarantine and replay behavior.

## dbt warehouse

After publishing bronze, change to `warehouse/` and run
`dbt build --profiles-dir .` from the activated environment. For a baseline-only
build, add `--vars '{"bronze_batch_glob":"001-full"}'`. Use a separate
`COMMERCE_DUCKDB_PATH` for comparisons to keep the full build available.
See the [warehouse design](docs/architecture/model-grain.md) for the model rules.

The build also creates sales, cash, customer and product marts. Consult the
[metric definitions](docs/data_dictionary/metrics.md) and run the
[example analysis](sql/analytics/commerce_review.sql) against the local database.

For a managed end-to-end build, run `python -m src.orchestration.run` after
generating sources. The [runbook](docs/runbooks/pipeline.md) explains backfills
and failure recovery. The [benchmark](docs/learning/performance.md) includes
measured timings and the query-plan comparison.

## Verified release

The [technical design](docs/handoff/technical-design.md) diagrams the star
schema and lineage and explains architecture trade-offs and cloud equivalents.
The [final audit](docs/handoff/validation.md) records clean-checkout setup,
measured performance, test results and known gaps. The combined fixture
reports 1191.25 USD net sales and 961.22 USD net cash. Both amounts reconcile
to their respective source events. Start with the
[completion report](docs/handoff/completion.md) to navigate every deliverable.
