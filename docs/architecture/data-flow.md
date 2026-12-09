# Warehouse architecture

```mermaid
flowchart TD
  S[Source batches] --> B[Bronze Parquet]
  B --> C[Silver dbt models]
  C --> G[Gold star schema]
  G --> M[Business marts]
  B --> O[Operational controls]
  G --> O
```

Source files represent change batches from simulated operational systems. Bronze retains immutable accepted payloads, source identity and batch metadata. Invalid rows go to quarantine with the original record and a reason. Silver normalizes types and timestamps, preserves source keys and deduplicates by source version. Gold owns business grain and historical relationships. Marts aggregate separate facts to a common grain before combining them. Operational controls record batch checksums, counts, outcomes and reconciliation.

Use DuckDB for single-process analytical SQL over local Parquet. This keeps execution reproducible, with limited writer concurrency. An exclusive local writer lock protects orchestration. The same source and batch ID with the same checksum is replayable. A conflicting checksum requires an explicit correction batch. Advance the processing checkpoint only after successful validation and publication.
