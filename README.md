# Global Commerce Enterprise Data Warehouse

A local portfolio project for a fictional multinational retailer. Finance needs weekly sales and refunds in a reporting currency. Sales needs country, channel and product performance. Customer Analytics needs repeat purchasing and historical segment analysis.

The planned stack is Python, DuckDB, dbt Core with dbt-duckdb, Parquet and pytest. Synthetic input is seeded and versioned by generation parameters. The project uses local compute with zero additional service costs.

Phase 1 defines the architecture. See [roadmap](PROJECT_ROADMAP.md), [status](PROJECT_STATUS.md) and [next session](NEXT_SESSION.md).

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
