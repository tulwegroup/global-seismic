"""Hash-chained provenance ledger."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from filelock import FileLock

from mvp01.errors import ValidationError
from mvp01.provenance.checksums import sha256_file
from mvp01.provenance.models import ProvenanceEvent

LEDGER_PATH = Path("data/provenance/events.jsonl")


def operator_id() -> str:
    """Return a local operator identifier for provenance."""

    return os.environ.get("USER") or os.environ.get("USERNAME") or "unknown-operator"


def code_commit() -> str:
    """Return current Git commit or a clear pre-commit sentinel."""

    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return "NO_GIT_COMMIT"
    commit = result.stdout.strip()
    if set(commit) == {"0"} or not commit:
        return "NO_GIT_COMMIT"
    return commit


def environment_hash() -> str:
    """Hash a stable subset of the local execution environment."""

    payload = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "package": "mvp01",
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


def _hash_payload(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _last_hash() -> str | None:
    if not LEDGER_PATH.exists():
        return None
    lines = [line for line in LEDGER_PATH.read_text(encoding="utf-8").splitlines() if line]
    if not lines:
        return None
    return str(json.loads(lines[-1])["event_sha256"])


def append_event(
    *,
    operation: str,
    input_artifact_ids: list[str],
    output_artifact_ids: list[str],
    config_paths: list[Path],
    artifact_checksums: dict[str, str],
    details: dict[str, Any] | None = None,
    gate_approval_reference: str | None = None,
) -> ProvenanceEvent:
    """Append and return a provenance event."""

    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    config_checksums = {
        str(path): sha256_file(path) for path in config_paths if path.exists() and path.is_file()
    }
    with FileLock(str(LEDGER_PATH) + ".lock"):
        previous = _last_hash()
        base: dict[str, Any] = {
            "event_id": str(uuid.uuid4()),
            "operation": operation,
            "input_artifact_ids": input_artifact_ids,
            "output_artifact_ids": output_artifact_ids,
            "config_paths": [str(path) for path in config_paths],
            "config_checksums": config_checksums,
            "code_commit": code_commit(),
            "environment_hash": environment_hash(),
            "timestamp_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "operator": operator_id(),
            "gate_approval_reference": gate_approval_reference,
            "artifact_checksums": artifact_checksums,
            "details": details or {},
            "previous_event_sha256": previous,
        }
        base["event_sha256"] = _hash_payload(base)
        event = ProvenanceEvent.model_validate(base)
        with LEDGER_PATH.open("a", encoding="utf-8") as handle:
            handle.write(event.model_dump_json() + "\n")
        return event


def read_events() -> list[ProvenanceEvent]:
    """Read all provenance events."""

    if not LEDGER_PATH.exists():
        return []
    return [
        ProvenanceEvent.model_validate_json(line)
        for line in LEDGER_PATH.read_text(encoding="utf-8").splitlines()
        if line
    ]


def verify_ledger() -> None:
    """Verify the event hash chain."""

    previous: str | None = None
    if not LEDGER_PATH.exists():
        return
    for line in LEDGER_PATH.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        payload = json.loads(line)
        event_hash = str(payload.pop("event_sha256"))
        if payload["previous_event_sha256"] != previous:
            raise ValidationError("Provenance hash chain is broken.")
        if _hash_payload(payload) != event_hash:
            raise ValidationError("Provenance event hash mismatch.")
        previous = event_hash
