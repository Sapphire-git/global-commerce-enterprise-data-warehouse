"""Compare one unpartitioned Parquet scan to a Hive-partitioned scan."""

import argparse
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import duckdb

QUERY = (Path(__file__).resolve().parents[1] / "sql/performance/market_month.sql").read_text(
    encoding="utf-8"
)


def benchmark(rows):
    with TemporaryDirectory() as temp, duckdb.connect(config={"threads": 1}) as connection:
        base = Path(temp)
        connection.execute("""
            create table events as
            select i % 12 as month_id, (i // 12) % 7 as market_id,
                   (i * 73 % 10000) as amount_cents
            from range(?) as fixture(i)
        """, [rows])
        flat = str(base / "flat.parquet")
        partition = str(base / "partitioned")
        connection.execute("copy events to ? (format parquet)", [flat])
        connection.execute("copy events to ? (format parquet, partition_by (month_id))", [partition])
        inputs = {"flat": flat, "partitioned": str(base / "partitioned/*/*.parquet")}
        expected = connection.execute(
            "select market_id, sum(amount_cents) from events where month_id = 3 group by 1 order by 1"
        ).fetchall()
        timings = {label: [] for label in inputs}
        for label, path in inputs.items():
            assert connection.execute(QUERY, [path]).fetchall() == expected
        for trial in range(7):
            labels = list(inputs) if trial % 2 == 0 else list(reversed(inputs))
            for label in labels:
                started = perf_counter()
                actual = connection.execute(QUERY, [inputs[label]]).fetchall()
                timings[label].append((perf_counter() - started) * 1000)
                assert actual == expected
        print(f"DuckDB {duckdb.__version__}, source rows={rows}, groups={len(expected)}")
        for label, path in inputs.items():
            print(f"{label} median_ms={median(timings[label]):.3f}, samples_ms="
                  f"{[round(value, 3) for value in timings[label]]}")
            print(connection.execute("explain " + QUERY, [path]).fetchone()[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=600_000)
    args = parser.parse_args()
    if args.rows < 12:
        parser.error("--rows must be at least 12")
    benchmark(args.rows)
