"""Artifact registry models."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class ControlClass(StrEnum):
    """Artifact control classes."""

    UNRESTRICTED = "unrestricted"
    GATE_A_CONTROLLED = "gate_a_controlled"
    GATE_B_CONTROLLED = "gate_b_controlled"
    QUARANTINED = "quarantined"
    PROHIBITED = "prohibited"


class SourceType(StrEnum):
    """Artifact source classes."""

    SYNTHETIC = "synthetic"
    INDEPENDENTLY_AUTHORIZED = "independently_authorized"
    F3 = "f3"
    UNKNOWN = "unknown"


class ArtifactType(StrEnum):
    """Supported artifact types."""

    REFERENCE_VOLUME = "reference_volume"
    OBSERVED_VOLUME = "observed_volume"
    GAP_MASK = "gap_mask"
    TRUTH_MASK = "truth_mask"
    PREDICTION_VOLUME = "prediction_volume"
    UNCERTAINTY_VOLUME = "uncertainty_volume"
    RENDERED_IMAGE = "rendered_image"
    MODEL_CHECKPOINT = "model_checkpoint"
    CONFIGURATION = "configuration"
    MANIFEST = "manifest"
    REPORT = "report"


class ArtifactRecord(BaseModel):
    """Immutable artifact registry record."""

    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    dataset_id: str
    artifact_type: ArtifactType
    source_type: SourceType
    control_class: ControlClass
    path: Path
    canonical_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    metadata_path: Path
    metadata_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    license_policy_id: str
    derivation_category: str
    created_at: datetime
    created_by: str
    provenance_event_id: str
    immutable: bool
    record_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    previous_record_sha256: str | None
