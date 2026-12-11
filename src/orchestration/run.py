"""Run bronze and dbt locally, promoting only a tested DuckDB database."""

import argparse
import json
import os
import re
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from src.ingestion.bronze import BATCH_PATTERN, publish
from src.ingestion.contracts import ENTITY_FIELDS

DBT_PROJECT = Path(__file__).resolve().parents[2] / "warehouse"


@contextmanager
def writer_lock(path):
    # The OS releases the lock if the process exits. Leave the file in place.
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as error:
                raise RuntimeError("Another warehouse writer holds the lock") from error
        else:
            import fcntl

            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError("Another warehouse writer holds the lock") from error
        yield


def select_deliveries(source, through):
    paths = sorted(
        (path for path in source.iterdir() if path.is_dir() and BATCH_PATTERN.fullmatch(path.name)),
        key=lambda path: int(path.name.split("-")[0]),
    )
    numbers = [int(path.name.split("-")[0]) for path in paths]
    if len(set(numbers)) != len(numbers):
        raise ValueError("Delivery sequence numbers must be unique")
    if through:
        names = [path.name for path in paths]
        if through not in names:
            raise ValueError(f"Unknown backfill cutoff {through}")
        paths = paths[: names.index(through) + 1]
    if not paths or not paths[0].name.endswith("-full") or any(
        not path.name.endswith("-incremental") for path in paths[1:]
    ):
        raise ValueError("Expected one initial full delivery followed by incremental deliveries")
    return paths


def build_candidate(candidate, files, log_directory, record):
    command = [
        sys.executable, "-m", "dbt.cli.main", "build",
        "--profiles-dir", str(DBT_PROJECT), "--project-dir", str(DBT_PROJECT),
        "--target-path", str(candidate.parent / "target"),
        "--log-path", str(log_directory),
        "--vars", json.dumps({"bronze_files": files}),
    ]
    env = {**os.environ, "COMMERCE_DUCKDB_PATH": str(candidate),
           "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}
    for attempt in (1, 2):
        record("build_started", attempt=attempt)
        try:
            subprocess.run(command, cwd=DBT_PROJECT, env=env, check=True, timeout=120)
        except subprocess.TimeoutExpired:
            record("build_timeout", attempt=attempt)
            if attempt == 2:
                raise
            candidate.unlink(missing_ok=True)
            candidate.with_suffix(".duckdb.wal").unlink(missing_ok=True)
        else:
            return


def run(data_root, through=None):
    if through is not None and not re.fullmatch(BATCH_PATTERN, through):
        raise ValueError("Invalid backfill cutoff")
    data_root = data_root.resolve()
    data_root.mkdir(parents=True, exist_ok=True)
    output = data_root / ("warehouse.duckdb" if through is None else f"backfill-{through}.duckdb")
    with writer_lock(data_root / ".warehouse-writer.lock"):
        run_id = uuid4().hex
        audit = data_root / "audit" / run_id
        audit.mkdir(parents=True)

        def record(state, **details):
            event = {"at_utc": datetime.now(timezone.utc).isoformat(), "state": state, **details}
            with (audit / "events.jsonl").open("a", encoding="utf-8") as journal:
                journal.write(json.dumps(event, sort_keys=True) + "\n")

        record("started", run_id=run_id, through=through, warehouse=output.name)
        try:
            deliveries = select_deliveries(data_root / "generated", through)
            raw = data_root / "raw"
            files = {entity: [] for entity in ENTITY_FIELDS}
            for delivery in deliveries:
                manifest = publish(delivery, raw)
                record("bronze_verified", batch_id=delivery.name, manifest=manifest)
                for entity in manifest["entities"]:
                    files[entity].append((raw / delivery.name / f"{entity}.parquet").as_posix())
            with TemporaryDirectory(prefix=".build-", dir=data_root) as temp:
                candidate = Path(temp) / output.name
                build_candidate(candidate, files, audit, record)
                record("validated")
                os.replace(candidate, output)
        except Exception as error:
            record("failed", error_type=type(error).__name__, message=str(error))
            raise
        record("succeeded")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("data"))
    parser.add_argument("--through", help="Build a separate backfill through this inclusive batch")
    args = parser.parse_args()
    print(run(args.data_root, args.through))
