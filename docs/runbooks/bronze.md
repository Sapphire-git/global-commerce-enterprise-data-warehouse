# Bronze operation

A delivery directory represents one batch. Publish a full delivery before an
incremental delivery. Each file is read once into memory so validation and
checksums describe the same bytes. This suits the synthetic dataset. Large
deliveries would need a streamed, immutable input snapshot.

Within `data/raw/<batch-id>/`, entity Parquet files contain batch ID, source
entity, one-based physical line number, original JSON payload and the typed
source update timestamp. The batch also contains `quarantine.parquet` with
the failed line, its original bytes in hex and reason codes. Additive JSON
fields remain in the accepted payload. Silver owns typed projection,
cross-entity validation and version deduplication.

The manifest records SHA-256 of inputs and outputs, counts, contract version
and each entity's maximum accepted update timestamp. The timestamp is
observational. A later delivery can carry a valid older event, so bronze
accepts files by batch ID and checksum and applies no timestamp cutoff.

The process writes under a temporary directory on the same filesystem and
renames the complete batch into place. Consumers should enumerate numeric
batch directories with a manifest. Following an interrupted process, retry
the original delivery. An unpublished temporary directory may be left by a
hard process kill and can be removed after confirming the writer is inactive.
An exact replay checks Parquet hashes and returns the existing manifest.
Changed bytes under the same ID raise a conflict. Deliver corrections under a
new batch ID. An output checksum failure requires restoration from trusted
inputs using a separate recovery location and integrity verification before
making the restored batch available. The atomic rename protects visibility
during a process failure. Power-loss durability is outside this guarantee.
