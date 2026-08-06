# Provenance

Every transformation appends an event to `data/provenance/events.jsonl`.
Events include input artifact references, output artifact references, config
checksums, code commit, environment hash, UTC timestamp, operator, artifact
checksums and operation details.

The ledger is hash chained. Verification recomputes each event hash and checks
that each event points to the previous event hash.
