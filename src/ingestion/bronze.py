"""Ingest immutable local JSON Lines deliveries into committed Parquet batches."""

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from src.ingestion.contracts import CONTRACT_VERSION, ENTITY_FIELDS, validation_errors

BATCH_PATTERN = re.compile(r"[0-9]{3,}-(full|incremental)")


def checksum(payload):
    return hashlib.sha256(payload).hexdigest()


def reject_constant(value):
    raise ValueError(f"Non-JSON constant: {value}")


def batch_inputs(source, kind):
    paths = sorted(source.glob("*.jsonl"))
    entities = {path.stem for path in paths}
    if not entities or entities - ENTITY_FIELDS.keys():
        raise ValueError("Delivery must contain recognized JSONL entities")
    if kind == "full" and entities != ENTITY_FIELDS.keys():
        raise ValueError("Full delivery requires every contract entity")
    return {path.stem: path.read_bytes() for path in paths}


def parse_rows(entity, payload):
    accepted, rejected = [], []
    for line_number, raw in enumerate(payload.split(b"\n"), 1):
        if not raw.strip():
            continue
        try:
            text = raw.decode("utf-8")
            record = json.loads(text, parse_constant=reject_constant)
            errors = validation_errors(entity, record)
        except ValueError:
            text = raw.decode("utf-8", errors="replace")
            errors = ["invalid_json_or_utf8"]
        if errors:
            rejected.append((entity, line_number, text, raw.hex(), json.dumps(errors)))
        else:
            accepted.append((entity, line_number, text, record["updated_at"]))
    return accepted, rejected


def write_parquet(connection, path, table, schema, rows):
    connection.execute(f"create or replace temp table {table} ({schema})")
    if rows:
        placeholders = ", ".join("?" for _ in rows[0])
        connection.executemany(f"insert into {table} values ({placeholders})", rows)
    connection.execute(f"copy {table} to ? (format parquet)", [str(path)])


def publish(source, root):
    batch_id = source.name
    match = BATCH_PATTERN.fullmatch(batch_id)
    if not match:
        raise ValueError("Expected a numeric batch ID ending in -full or -incremental")
    kind = match[1]
    entities = batch_inputs(source, kind)
    root.mkdir(parents=True, exist_ok=True)
    target = root / batch_id
    input_hashes = {entity: checksum(payload) for entity, payload in entities.items()}

    if target.exists():
        return verify_replay(target, input_hashes)
    if kind == "incremental" and not any(
        p.parent.name.endswith("-full") for p in root.glob("*/manifest.json")
        if BATCH_PATTERN.fullmatch(p.parent.name)
    ):
        raise ValueError("Publish a full batch before incremental deliveries")
    manifest = {
        "batch_id": batch_id,
        "kind": kind,
        "contract_version": CONTRACT_VERSION,
        "input_sha256": input_hashes,
        "entities": {},
    }
    with TemporaryDirectory(prefix=".pending-", dir=root) as temporary:
        staged = Path(temporary) / batch_id
        staged.mkdir()
        with duckdb.connect() as connection:
            write_delivery(connection, staged, entities, manifest)
        manifest["output_sha256"] = {
            path.name: checksum(path.read_bytes()) for path in sorted(staged.glob("*.parquet"))
        }
        (staged / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                              encoding="utf-8")
        try:
            staged.rename(target)
        except OSError:
            if target.is_dir():
                return verify_replay(target, input_hashes)
            raise
    return manifest


def write_delivery(connection, staged, entities, manifest):
    batch_id = manifest["batch_id"]
    quarantine = []
    for entity, payload in entities.items():
        accepted, rejected = parse_rows(entity, payload)
        quarantine.extend((batch_id, *row) for row in rejected)
        write_parquet(
            connection, staged / f"{entity}.parquet", "accepted",
            "batch_id varchar, source_entity varchar, source_line bigint, payload json, source_updated_at timestamptz",
            [(batch_id, *row) for row in accepted],
        )
        watermark = max((datetime.fromisoformat(row[3]) for row in accepted), default=None)
        manifest["entities"][entity] = {
            "accepted": len(accepted),
            "rejected": len(rejected),
            "max_source_updated_at": watermark.isoformat() if watermark else None,
        }
    write_parquet(
        connection, staged / "quarantine.parquet", "quarantine",
        "batch_id varchar, source_entity varchar, source_line bigint, raw_payload varchar, raw_hex varchar, errors json",
        quarantine,
    )


def verify_replay(target, inputs):
    manifest = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
    if manifest["input_sha256"] != inputs:
        raise ValueError(f"Conflicting source bytes for batch {target.name}")
    outputs = manifest["output_sha256"]
    paths = {path.name: path for path in target.glob("*.parquet")}
    if paths.keys() != outputs.keys() or any(
        checksum(path.read_bytes()) != outputs[name] for name, path in paths.items()
    ):
        raise ValueError(f"Published Parquet integrity check failed for batch {target.name}")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="One generated delivery directory")
    parser.add_argument("--root", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    print(json.dumps(publish(args.source, args.root), sort_keys=True))
