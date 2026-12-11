# Development log

## Session 1 — 9 December 2026, IST

Phase 1. Defined scope, architecture, grains, repository safeguards and milestone gates. Review the first five commits for the independently versioned deliverables. This entry closes the session and records the Phase 2 plan.

Learning example: one order line with two payment attempts and two returns produces four rows when facts are joined directly. Define the report grain and aggregate each fact before combining their metrics.

Validation: design documents reviewed for cross-layer consistency. Git whitespace and connectivity checks run at session close. The current shell did not resolve Python, py or uv on PATH. Runtime validation depends on finding or setting up an available local Python installation. The connected GitHub repository listing had no dedicated warehouse repository, so this session used local Git.

## Session 2 — 10 December 2026, 11:00 AM IST

Phase 2 reached its exit gate. See the [roadmap](PROJECT_ROADMAP.md) for the
ten-gate progress rubric. The seven commits in this session cover runtime,
contract, reference and catalog fixtures, transaction fixtures, change
delivery, tests and handoff.

- Runtime pins direct dependencies in `requirements.txt` and configures
  the local adapter in `warehouse/`. Keeping the adapter in the same minor
  series as dbt Core reduces compatibility risk. Transitive dependencies
  still resolve at installation.
- The [source delivery contract](docs/data_dictionary/source-delivery.md)
  defines nine source grains, types and the version envelope. JSON Lines
  allows per-row parsing and quarantine in the upcoming bronze implementation.
- `references()` and `catalogs()` in `src/generators/sources.py` use governed
  lookup records. `transactions()` uses a private seeded RNG and integer
  cents, with deterministic split captures and partial refunds. Market-local
  dates select FX independently of the UTC timestamp.
- `changes()` delivers a replay, old-order correction, late fact, retroactive
  dimension, invalid quantity, missing currency and additive field.
  `generate()` emits sorted JSON keys and LF bytes for checksum reproducibility.
- `tests/test_sources.py` verifies identical seed outputs, changed-seed
  differences, FX date coverage, captured totals and expected anomalies.

Validation on Python 3.12.16: `python -m pip install -r requirements.txt`
succeeded and `python -m pip check` reported no broken requirements.
`python -m pytest -q` passed all three tests. `python -m src.generators.sources`
generated the two deliveries. From `warehouse/`,
`dbt debug --profiles-dir .` with telemetry disabled passed and connected
to local DuckDB. Start with generated deliveries or create the root `data/`
directory before running the default dbt profile.

Learning example: O002 occurs at 22:30 UTC on January 1 but its Indian market
business date is January 2. Its INR-to-USD FX lookup uses January 2. In an
interview, explain why storing both timestamps and business dates preserves
auditability while reporting against the correct local calendar.

Open items and planned commits are in [next session](NEXT_SESSION.md).

## Session 3 — 10 December 2026, 5:02 PM IST

Phase 3 reached its gate. The executable contract validates required scalar
types, time formats, enumerations and numeric ranges. The bronze publisher
holds source bytes stable for hashing and parsing, preserves JSON in Parquet,
stages a manifest and quarantine beside accepted rows, and publishes by
directory rename. See `src/ingestion/contracts.py` and
`src/ingestion/bronze.py`. Cross-entity checks and deduplication belong in
silver. The [runbook](docs/runbooks/bronze.md) covers replay and failure
boundaries.

Validation: generated the fixtures and ran the CLI for both deliveries.
The full batch accepted 58 rows. The incremental batch accepted seven rows
and quarantined two. `python -m pytest -q` passed all six tests, including
additive-field preservation, unchanged replay, conflict rejection,
checksum failure and retry after an injected failure before publication.

Learning example: O001 appears identically in two different deliveries.
Bronze preserves both occurrences for audit. Replay of the entire incremental
delivery returns the existing manifest, while silver will select a single
record for the O001 business key. Ask how those two levels of idempotency
support traceability and safe reruns.

## Session 4 — 10 December 2026, 9:00 PM IST

Built nine staging views and nine intermediate views, six dimensions and
three facts. Staging casts JSON to explicit types. Intermediate views keep
the latest source version per grain. Gold uses half-open effective intervals
and USD FX by each fact's business date. Returns use original order-line
attribution while retaining their own event time and currency. Runtime
instructions are in the README and design choices in the model-grain guide.

Validation: `dbt build --profiles-dir .` passed 34 nodes (27 models and
seven tests) on each of two separate DuckDB databases. The baseline build
selected 001-full with the bronze_batch_glob variable. The second build selected
both batches. Direct DuckDB assertions confirmed 14 order lines in the combined
build, one O001, corrected O002 channel WEB at version 2, and the expected
customer and product attributes on O001, O004 and O007. `python -m pytest -q`
passed all six tests. Gold currently rebuilds tables on each run.

Learning example: O004 initially maps to UNKNOWN because C004 has yet to
arrive. The incremental batch carries an effective start before the O004
event, so the next fact build maps O004 to the historical customer row.
Update time orders source corrections while effective time determines which
customer version applies. An interview follow-up is how an incremental fact
model would selectively rebuild affected facts after an interval changes.

## Session 5 — 11 December 2026, 11:03 AM IST

Phase 6 met its roadmap gate. Four marts implement monthly sales and cash,
customer lifetime metrics and product returns. Review their grains in
`docs/data_dictionary/metrics.md`. Sales independently aggregates orders and
refunds before joining. Cash stacks payment and refund events with UNION ALL.
Customers roll up by natural ID and products count posted-return order lines
after preaggregating return rows. SQL examples are in
`sql/analytics/commerce_review.sql`.

Validation: `dbt build --profiles-dir .` passed 41 nodes (31 models and 10
tests) for both the baseline-only and combined delivery set in separate
DuckDB files. Six pytest tests passed. New tests check cross-entity references,
monthly currency cash against independently converted source amounts, and USD
sales across the sales, customer and product marts.

| Fixture | Fulfilled orders | Gross USD | Discount USD | Refund USD | Net sales USD | Captured USD | Net cash USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 11 | 997.68 | 7.34 | 29.09 | 961.25 | 990.31 | 961.22 |
| Combined | 13 | 1229.68 | 9.34 | 29.09 | 1191.25 | 990.31 | 961.22 |

Both builds had 13 attempts and 12 captures. The combined fixture adds
two fulfilled orders without payment delivery. Cash and sales also round
different source events independently. Ask how joining split payment attempts
to refund lines would affect both reported measures.

## Session 6 — 11 December 2026, 5:01 PM IST

Phases 7 and 8 reached their roadmap gates. Managed runs select explicit
bronze files, take a single-writer lock and promote a separate candidate only
after dbt succeeds. A cutoff builds an isolated inclusive-prefix backfill.
The run journal records bronze hashes, build attempts and terminal states.

Validation: the managed CLI completed 41 dbt nodes. Pytest passed all nine
tests, including a real missing-FX dbt failure that preserved the live
database byte for byte, a corrected retry, a baseline-only backfill (12
order lines versus 14 in the original live output), lock contention and
a simulated timeout. The benchmark compared seven identical market
aggregates from 600,000 rows. Flat median was 5.435 ms and partitioned median
was 1.545 ms. EXPLAIN reported 1 of 12 files scanned for month partitioning.

Learning example: missing FX passed bronze scalar validation but failed dbt
business validation. The staged database contained new rows, yet published
readers retained their previous validated data. In an interview, explain
which checks belong in bronze and which require cross-entity context.

## Session 7 — 11 December 2026, 9:01 PM IST

Completed the local readiness and handoff gates. Added opt-in native dbt
incremental order staging keyed by immutable batch/line and completed the
technical design, learning handbook, offline HTML, and interview,
presentation and portfolio material. [Final audit](docs/handoff/validation.md)
records the clean-clone commands, results and gaps.

Validation: fresh clone and environment, pip check, nine pytest checks, and
41 dbt nodes each for live, bounded backfill and three native incremental
runs. The clean benchmark measured 4.275 ms flat versus 1.382 ms partitioned
and scanned one of 12 files with partition pruning.

Learning example: the incremental staging table retains 16 distinct
delivery occurrences, while 14 business order lines remain after source
version selection. In an interview, explain which identity prevents an
append replay and which identity prevents a duplicate sale.
