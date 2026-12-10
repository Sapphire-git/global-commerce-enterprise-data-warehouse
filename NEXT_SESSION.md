# Next session

Phase 3 objective: ingest the historical and incremental JSON Lines deliveries
into immutable local Parquet and prove safe replay.

Planned commits cover (1) executable contracts and versioned validation,
(2) full bronze ingestion, (3) incremental batch handling and watermark
metadata, (4) deterministic batch manifests and checksums, (5) quarantine
and additive-schema handling, and (6) replay, conflict and failure checks
with the handoff. Read the source delivery contract first. Keep source version
deduplication in silver and preserve transport duplicates in raw delivery
history. Learn why a replay of an identical batch differs from a higher
version of a previously delivered business key.
