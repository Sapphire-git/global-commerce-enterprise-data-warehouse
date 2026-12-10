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
