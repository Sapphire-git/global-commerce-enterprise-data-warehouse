import json
import subprocess

import duckdb
import pytest

from src.generators.sources import generate
from src.orchestration.run import build_candidate, run, writer_lock


def order_count(path):
    with duckdb.connect(str(path), read_only=True) as connection:
        return connection.sql("select count(*) from fact_order_line").fetchone()[0]


def test_replay_backfill_and_failed_dbt_promotion(tmp_path):
    deliveries = tmp_path / "generated"
    generate(deliveries, 42)
    live = run(tmp_path)
    first_contents = live.read_bytes()
    assert order_count(live) == 14
    baseline = run(tmp_path, "001-full")
    assert order_count(baseline) == 12
    assert live.read_bytes() == first_contents

    bad_batch = deliveries / "003-incremental"
    bad_batch.mkdir()
    sample = json.loads((deliveries / "001-full" / "order_line.jsonl").read_text().splitlines()[0])
    sample.update(order_id="BROKEN_FX", business_date="2026-01-31")
    (bad_batch / "order_line.jsonl").write_text(json.dumps(sample) + "\n")
    with pytest.raises(subprocess.CalledProcessError):
        run(tmp_path)
    assert live.read_bytes() == first_contents
    journals = [path.read_text().splitlines() for path in (tmp_path / "audit").glob("*/events.jsonl")]
    assert any(json.loads(events[-1])["state"] == "failed" for events in journals)
    assert (tmp_path / "raw" / bad_batch.name / "manifest.json").exists()

    # Simulate a corrected delivery with a new source version and valid FX date.
    corrected = deliveries / "004-incremental"
    corrected.mkdir()
    sample.update(version=2, business_date="2026-01-01")
    (corrected / "order_line.jsonl").write_text(json.dumps(sample) + "\n")
    assert run(tmp_path) == live
    assert order_count(live) == 15


def test_writer_lock_releases_on_error(tmp_path):
    path = tmp_path / "writer.lock"
    with writer_lock(path):
        with pytest.raises(RuntimeError, match="Another warehouse writer"):
            with writer_lock(path):
                pytest.fail("Acquired a second writer lock")
    with writer_lock(path):
        assert path.exists()


def test_build_retries_timeout_from_clean_candidate(tmp_path, monkeypatch):
    candidate = tmp_path / "warehouse.duckdb"
    states = []

    def timeout_then_success(command, **kwargs):
        assert not candidate.exists()
        candidate.write_bytes(b"candidate")
        if len(states) == 1:
            raise subprocess.TimeoutExpired(command, timeout=120)

    monkeypatch.setattr(subprocess, "run", timeout_then_success)
    build_candidate(candidate, {}, tmp_path, lambda state, **_: states.append(state))
    assert states == ["build_started", "build_timeout", "build_started"]
