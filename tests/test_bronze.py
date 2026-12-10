import json

import duckdb
import pytest

from src.generators.sources import generate
from src.ingestion.bronze import publish


@pytest.fixture
def delivery(tmp_path):
    source = tmp_path / "source"
    generate(source, 42)
    return source / "001-full", source / "002-incremental", tmp_path / "raw"


def test_full_incremental_and_quarantine(delivery):
    full, change, root = delivery
    with pytest.raises(ValueError, match="full batch"):
        publish(change, root)
    base = publish(full, root)
    delta = publish(change, root)
    assert sum(item["accepted"] for item in base["entities"].values()) == 58
    assert delta["entities"]["order_line"] == {
        "accepted": 4, "rejected": 2, "max_source_updated_at": "2026-01-06T00:00:00+00:00",
    }
    with duckdb.connect() as connection:
        accepted = connection.execute(
            "select json_extract_string(payload, '$.sales_rep_id') from read_parquet(?) "
            "where json_extract_string(payload, '$.order_id') = 'O014'",
            [str(root / change.name / "order_line.parquet")],
        ).fetchall()
        rejected = connection.execute(
            "select source_line, errors from read_parquet(?) order by source_line",
            [str(root / change.name / "quarantine.parquet")],
        ).fetchall()
    assert accepted == [("REP01",)]
    assert [(line, json.loads(errors)) for line, errors in rejected] == [
        (4, ["invalid_quantity"]), (5, ["invalid_currency"]),
    ]


def test_replay_conflict_and_integrity(delivery):
    full, change, root = delivery
    publish(full, root)
    expected = publish(change, root)
    manifest = root / change.name / "manifest.json"
    before = manifest.stat().st_mtime_ns
    assert publish(change, root) == expected
    assert manifest.stat().st_mtime_ns == before
    source = change / "order_line.jsonl"
    original = source.read_bytes()
    source.write_bytes(original + b"\n")
    with pytest.raises(ValueError, match="Conflicting source bytes"):
        publish(change, root)
    source.write_bytes(original)
    (root / change.name / "order_line.parquet").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="integrity check failed"):
        publish(change, root)


def test_failed_publish_can_retry(delivery, monkeypatch):
    full, _, root = delivery
    from src.ingestion import bronze

    def fail_after_write(*args):
        original(*args)
        raise RuntimeError("injected write failure")

    original = bronze.write_delivery
    with monkeypatch.context() as patch:
        patch.setattr(bronze, "write_delivery", fail_after_write)
        with pytest.raises(RuntimeError, match="injected"):
            publish(full, root)
    assert list(root.iterdir()) == []
    assert publish(full, root)["kind"] == "full"
