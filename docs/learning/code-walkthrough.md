# Code walkthrough

1. `src/generators/sources.py` uses integer cents and a private seeded RNG,
   then emits deterministic full and incremental JSON Lines.
2. `src/ingestion/contracts.py` validates required field types. `publish()`
   in `src/ingestion/bronze.py` writes immutable Parquet and a manifest, with
   per-row quarantine and checksum-verified replay.
3. `src/orchestration/run.py` selects a batch prefix, locks the data root,
   validates bronze, and runs dbt in a candidate database. Only a successful
   build replaces the output. Read `tests/test_orchestration.py` for the
   failure scenario.
4. `warehouse/macros/bronze_relation.sql` binds managed builds to specific
   files. The staging models cast source fields to dates, timestamps and
   decimals. `latest_source_version.sql` selects one version per business
   key or per key and dimension effective start.
5. `history_dimension.sql` creates half-open intervals and a reserved unknown
   row. `fact_order_line.sql` resolves historical attribution, while payment
   and return facts retain their distinct grains and use event-date FX.
6. `warehouse/models/marts/` aggregates each fact at the appropriate grain.
   `warehouse/tests/` checks keys, time intervals, FX and financial totals.
   `sql/analytics/commerce_review.sql` contains example report queries.

Study exercise: compare O004 in the full-only backfill and the combined
warehouse. Trace the change from the late C004 delivery through its staged
effective timestamp, customer version key and order fact. Explain how the
candidate database makes this repair visible only after dbt tests pass.
