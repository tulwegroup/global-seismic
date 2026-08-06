"""Provenance ledger models."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ProvenanceEvent(BaseModel):
    """Hash-chained provenance event."""

    model_config = ConfigDict(extra="forbid")

    event_id: str
    operation: str
    input_artifact_ids: list[str]
    output_artifact_ids: list[str]
    config_paths: list[Path]
    config_checksums: dict[str, str]
    code_commit: str
    environment_hash: str
    timestamp_utc: datetime
    operator: str
    gate_approval_reference: str | None
    artifact_checksums: dict[str, str]
    details: dict[str, Any]
    previous_event_sha256: str | None
    event_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
