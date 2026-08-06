"""Append-only JSONL artifact registry."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from filelock import FileLock

from mvp01.errors import ArtifactError
from mvp01.provenance.checksums import canonical_sha256
from mvp01.registry.models import ArtifactRecord, ArtifactType, ControlClass, SourceType
from mvp01.registry.policies import (
    enforce_registration_policy,
    enforce_use_policy,
    validate_under_approved_root,
)

REGISTRY_PATH = Path("data/registry/artifacts.jsonl")


def _hash_record(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _last_record_hash() -> str | None:
    if not REGISTRY_PATH.exists():
        return None
    lines = [line for line in REGISTRY_PATH.read_text(encoding="utf-8").splitlines() if line]
    if not lines:
        return None
    return str(json.loads(lines[-1])["record_sha256"])


def read_records() -> list[ArtifactRecord]:
    """Read all registry records."""

    if not REGISTRY_PATH.exists():
        return []
    return [
        ArtifactRecord.model_validate_json(line)
        for line in REGISTRY_PATH.read_text(encoding="utf-8").splitlines()
        if line
    ]


def get_record(artifact_id: str) -> ArtifactRecord:
    """Return the newest immutable record for an artifact identifier."""

    for record in reversed(read_records()):
        if record.artifact_id == artifact_id:
            return record
    raise ArtifactError(f"Unknown artifact_id: {artifact_id}")


def append_record(
    *,
    artifact_id: str,
    dataset_id: str,
    artifact_type: ArtifactType,
    source_type: SourceType,
    control_class: ControlClass,
    path: Path,
    metadata_path: Path,
    license_policy_id: str,
    derivation_category: str,
    created_by: str,
    provenance_event_id: str,
) -> ArtifactRecord:
    """Append an immutable artifact record after policy and checksum validation."""

    validate_under_approved_root(path)
    validate_under_approved_root(metadata_path)
    enforce_registration_policy(source_type, control_class)
    checksum, _manifest = canonical_sha256(path)
    metadata_checksum, _ = canonical_sha256(metadata_path)
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(REGISTRY_PATH) + ".lock"):
        previous = _last_record_hash()
        base: dict[str, Any] = {
            "artifact_id": artifact_id,
            "dataset_id": dataset_id,
            "artifact_type": artifact_type.value,
            "source_type": source_type.value,
            "control_class": control_class.value,
            "path": str(path),
            "canonical_sha256": checksum,
            "metadata_path": str(metadata_path),
            "metadata_sha256": metadata_checksum,
            "license_policy_id": license_policy_id,
            "derivation_category": derivation_category,
            "created_at": datetime.now(UTC).isoformat(),
            "created_by": created_by,
            "provenance_event_id": provenance_event_id,
            "immutable": True,
            "previous_record_sha256": previous,
        }
        base["record_sha256"] = _hash_record(base)
        record = ArtifactRecord.model_validate(base)
        with REGISTRY_PATH.open("a", encoding="utf-8") as handle:
            handle.write(record.model_dump_json() + "\n")
        return record


def resolve_artifact(artifact_id: str, expected_type: ArtifactType | None = None) -> ArtifactRecord:
    """Resolve an artifact id to a controlled path and verify policy/checksum."""

    record = get_record(artifact_id)
    if expected_type is not None and record.artifact_type is not expected_type:
        raise ArtifactError(f"Artifact {artifact_id} is not {expected_type.value}.")
    enforce_use_policy(record.source_type, record.control_class)
    actual, _ = canonical_sha256(record.path)
    if actual != record.canonical_sha256:
        raise ArtifactError(f"Checksum verification failed for artifact {artifact_id}.")
    metadata_actual, _ = canonical_sha256(record.metadata_path)
    if metadata_actual != record.metadata_sha256:
        raise ArtifactError(f"Metadata checksum verification failed for artifact {artifact_id}.")
    return record
