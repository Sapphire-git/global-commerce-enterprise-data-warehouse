# Final validation report

Executed on 11 December 2026 in a fresh native Git clone of the runtime tree
from public main plus the incremental staging change, using Linux and a new
Python 3.12.16 environment. `pip install -r requirements.txt` and
`pip check` passed. The audit used local synthetic workloads only.

| Acceptance criterion | Verified evidence |
|---|---|
| Clean checkout and dependency compatibility | Fresh clone and virtual environment. dbt 1.10.15, adapter 1.10.0 and DuckDB 1.4.4 worked together. |
| Repeatable source delivery | Pytest verified 12 byte-identical files for repeated seed 42 and different output for seed 43. |
| Full and incremental load | Default managed run passed 41 dbt nodes (31 models, 10 tests). Bronze accepted 58 baseline rows and seven incremental rows. |
| Replay and quarantine | Pytest checked identical batch replay, conflicting bytes and checksum failure. Incremental delivered two invalid rows to quarantine. |
| History and late-arrival resolution | Baseline and combined fixtures exercise UNKNOWN and late C004, O002 source correction and historical customer and product keys. |
| Business metrics and finance | Warehouse had 14 order lines, 1191.25 USD net sales and 961.22 USD net cash. Backfill had 12 order lines, 961.25 USD net sales and 961.22 USD net cash. Independent dbt totals reconcile sales, payments, refunds and event-date FX. |
| Reliability and backfill | Nine pytest tests passed. A missing-FX build preserved the previous database, a higher-version correction succeeded, and baseline-prefix backfill wrote a separate file. |
| Native incremental materialization | Baseline, combined and replay direct dbt builds each passed 41 nodes. Replay left 16 distinct staged batch/line pairs and 14 deduplicated facts. |
| Measured performance | 600,000 rows, seven warm reads per layout. Flat median 4.275 ms and partitioned median 1.382 ms. Seven equal result groups. EXPLAIN selected 1 of 12 partition files. |
| Design, operations and final deliverables | See the [completion report](completion.md) for ten handoff document links and a study sequence. |
| Zero additional service costs | All runs used local tools and synthetic data. No hosted workloads or paid CI were configured. |

Commands: create and activate a fresh virtual environment, install
`requirements.txt`, run `python -m pip check`, `python -m src.generators.sources`,
`python -m src.orchestration.run`, `python -m src.orchestration.run --through 001-full`,
`python -m pytest -q` and `python scripts/benchmark_parquet.py`. Reproduce
the three direct dbt runs using the [incremental exercise](../runbooks/pipeline.md#native-dbt-incremental-staging-exercise).

## Recorded gaps and limits

- Native incremental materialization covers order staging in an opt-in
  exercise. Managed gold and marts rebuild from history. The benchmark
  measures partition pruning, and does not compare full versus incremental
  build timings or join strategies.
- The synthetic source has a single populated reporting month and partial
  returned amounts without returned quantities. Monthly growth is implemented
  but the fixture does not exercise two consecutive months. Return rate uses
  order lines. A dedicated simulated freshness SLA check is unimplemented.
- Windows locking code is present but the final audit ran on Linux.
  Local promotion assumes a same-filesystem rename and cooperative writers.
- No live CDC, distributed performance evidence or cloud deployment is claimed.
  The repo has no separate license grant.
