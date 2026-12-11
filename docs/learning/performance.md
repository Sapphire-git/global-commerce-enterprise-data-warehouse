# Local Parquet benchmark

Run `python scripts/benchmark_parquet.py` from the repository root. It creates
600,000 synthetic rows in 12 month buckets, writes both layouts, and compares
each query result with an in-memory reference. DuckDB 1.4.4 ran with one
thread, one warm-up per layout and seven alternating timed reads. The timings
include SQL execution and fetching, and exclude dataset creation.

| Layout | Median | Seven samples in ms |
|---|---:|---|
| Unpartitioned | 5.435 ms | 5.445, 5.349, 5.435, 5.427, 5.517, 5.435, 5.599 |
| Hive month partitions | 1.545 ms | 1.674, 1.514, 1.545, 1.465, 1.700, 1.516, 1.867 |

Both returned seven identical market aggregates. EXPLAIN showed
`READ_PARQUET` with `Filters: month_id=3` for the flat file and a file filter
with `Scanning Files: 1/12` for the partitioned layout. Both scans projected
only market and amount for aggregation. These local warm-run timings depend
on the CPU, filesystem, dataset ordering and query shape. The production
bronze layout is batch-oriented. The comparison isolates event-month
partitioning and does not measure the full warehouse build.

Partition on columns that commonly constrain reads and have manageable
cardinality. A high-cardinality partition key can create many small files.
Distributed warehouses add planning, remote IO, shuffle and concurrency
considerations absent from this single-thread test.
