"""Append-only audit logging for permission decisions."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from filelock import FileLock

from mvp01.governance.models import Gate, Operation

AUDIT_PATH = Path("data/provenance/audit.jsonl")


def _operator() -> str:
    return os.environ.get("USER") or os.environ.get("USERNAME") or "unknown-operator"


def append_audit_event(
    *,
    operation: Operation,
    allowed: bool,
    gate: Gate | None,
    project_state_checksum: str,
    approval_record_checksum: str | None,
    caller: str,
    denial_reason: str | None,
) -> None:
    """Record a permission decision without mutating gate state."""

    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    event: dict[str, Any] = {
        "operation": operation.value,
        "allowed": allowed,
        "gate_evaluated": gate.value if gate else None,
        "project_state_checksum": project_state_checksum,
        "approval_record_checksum": approval_record_checksum,
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "caller": caller,
        "operator": _operator(),
        "denial_reason": denial_reason,
    }
    encoded = json.dumps(event, sort_keys=True, separators=(",", ":"))
    event["event_sha256"] = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    with FileLock(str(AUDIT_PATH) + ".lock"), AUDIT_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")
