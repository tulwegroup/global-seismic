# Artifact Model

Artifacts are recorded in append-only JSONL at `data/registry/artifacts.jsonl`.
Every record includes an artifact id, dataset id, type, source type, control
class, controlled path, metadata path, canonical checksums, provenance event id
and hash-chain fields.

File artifacts use SHA-256 over raw bytes. Directory artifacts use a canonical
manifest of relative POSIX paths, file sizes and file SHA-256 values. The
directory checksum is the SHA-256 of that manifest.

Records are immutable. Corrections create new records rather than mutating old
ones.
