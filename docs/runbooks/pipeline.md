# Local pipeline runbook

Use Python 3.12 with the pinned dependencies. From the checkout root:

```sh
python -m src.generators.sources
python -m src.orchestration.run
python -m src.orchestration.run --through 001-full
python -m pytest -q
```

The first pipeline command publishes `data/warehouse.duckdb`. The backfill
builds `data/backfill-001-full.duckdb` from the inclusive delivery prefix
and leaves the live database unchanged. Close database clients before
promotion, particularly on Windows. Run one managed writer per data root.
Direct bronze and dbt tools should not write to the same root concurrently.

Review `data/audit/<run-id>/events.jsonl` and its dbt log on failure. A dbt
timeout gets one retry from a fresh candidate. A data-quality failure leaves
the tested live database in place and requires a corrected delivery under a
new batch ID with a higher source version for the affected key. Rerun
the original command once the correction is present. Bronze compares
checksums before replaying an existing batch. A conflicting batch or corrupt
Parquet requires manual investigation and the bronze recovery procedure.

During a hard kill, the OS releases the writer lock. A candidate directory
can remain unpublished. Verify that no writer is active before removing that
directory. A kill between replacement and the final audit event can leave a
validated database with an incomplete journal. Run the same pipeline again
to converge on a tested database and complete journal. Keep audit files local
because dbt logs can include absolute paths. The publish guarantee depends on
same-filesystem replacement and excludes power-loss durability.
