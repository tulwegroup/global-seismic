"""Gate and project-state models."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class Gate(StrEnum):
    """Authorization gates."""

    GATE_A = "gate_a"
    GATE_B = "gate_b"


class Operation(StrEnum):
    """Operations whose permissions are derived from gate state."""

    USE_SYNTHETIC = "use_synthetic_data"
    REGISTER_UNRESTRICTED_ARTIFACT = "register_unrestricted_artifact"
    VALIDATE_UNRESTRICTED_ARTIFACT = "validate_unrestricted_artifact"
    DOWNLOAD_F3 = "download_f3"
    INSPECT_F3 = "inspect_f3"
    CONVERT_F3 = "convert_f3"
    TRAIN_ON_F3 = "train_on_f3"
    FIT_BASELINES_ON_F3 = "fit_baselines_on_f3"
    PARTITION_F3 = "partition_f3"
    PREPROCESS_F3 = "preprocess_f3"
    PUBLISH_F3_DERIVATIVES = "publish_f3_derivatives"


class GateApproval(BaseModel):
    """Gate approval data read from project_state.yaml."""

    model_config = ConfigDict(extra="forbid")

    approved: bool
    approval_date: datetime | None
    approved_by: list[str] = Field(default_factory=list)
    approval_record_path: Path | None
    approval_record_sha256: str | None


class ProjectState(BaseModel):
    """Complete project-state document."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str
    project_id: str
    project_version: str
    gate_a: GateApproval
    gate_b: GateApproval
