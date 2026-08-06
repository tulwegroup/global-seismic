"""Gate-A data models."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from mvp01.governance.models import Operation


class GateAError(RuntimeError):
    """Controlled Gate-A tooling error."""


class PackageClassification(StrEnum):
    """Gate-A package classification categories."""

    REFERENCE_CANDIDATE = "reference_candidate"
    REQUIRED_GEOMETRY = "required_geometry"
    QUARANTINED_DERIVED = "quarantined_derived"
    QUARANTINED_INTERPRETATION = "quarantined_interpretation"
    QUARANTINED_WELL_DATA = "quarantined_well_data"
    QUARANTINED_AUXILIARY = "quarantined_auxiliary"
    UNKNOWN_REQUIRES_REVIEW = "unknown_requires_review"
    PROHIBITED = "prohibited"


class ExpectedSize(BaseModel):
    """Approved download size range."""

    model_config = ConfigDict(extra="forbid")

    minimum: int
    maximum: int


class Custodian(BaseModel):
    """Authorized data custodian."""

    model_config = ConfigDict(extra="forbid")

    name: str
    operator_id: str
    organization: str


class DatasetApproval(BaseModel):
    """Approved dataset and URL constraints."""

    model_config = ConfigDict(extra="forbid")

    dataset_id: str
    project_name: str
    source_type: str
    approved_project_page_url: HttpUrl
    approved_download_url: HttpUrl
    approved_hosts: list[str]
    approved_redirect_hosts: list[str] = Field(default_factory=list)
    expected_license: str
    expected_archive_format: str
    expected_size_bytes: ExpectedSize


class RightsEvidence(BaseModel):
    """Rights evidence paths and checksums."""

    model_config = ConfigDict(extra="forbid")

    clarification_eml_path: Path
    clarification_eml_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    clarification_pdf_path: Path
    clarification_pdf_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    license_snapshot_path: Path
    license_snapshot_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    project_page_snapshot_path: Path
    project_page_snapshot_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


class Signatory(BaseModel):
    """Approval signatory."""

    model_config = ConfigDict(extra="forbid")

    name: str
    role: str


class Signatories(BaseModel):
    """Required Gate-A signatories."""

    model_config = ConfigDict(extra="forbid")

    rights_reviewer: Signatory
    project_lead: Signatory
    data_custodian: Signatory


class GateAApproval(BaseModel):
    """Machine-readable Gate-A approval record."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str
    approval_id: str
    project_id: str
    gate: str
    approved: bool
    effective_at: datetime
    expires_at: datetime
    authorized_data_custodian: Custodian
    authorized_operations: list[Operation]
    prohibited_operations: list[str]
    dataset: DatasetApproval
    rights_evidence: RightsEvidence
    signatories: Signatories
    signed_approval_pdf_path: Path
    signed_approval_pdf_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")

    @model_validator(mode="after")
    def reject_operation_conflicts(self) -> GateAApproval:
        conflicts = {op.value for op in self.authorized_operations} & set(
            self.prohibited_operations
        )
        if conflicts:
            raise ValueError(f"Authorized/prohibited operation conflict: {sorted(conflicts)}")
        return self


class ArchiveLimits(BaseModel):
    """Safe extraction limits."""

    model_config = ConfigDict(extra="forbid")

    max_extracted_bytes: int = 100_000_000
    max_file_size: int = 25_000_000
    max_file_count: int = 10_000
    max_depth: int = 12
    max_compression_ratio: float = 100.0


class ManifestEntry(BaseModel):
    """Source package manifest entry."""

    model_config = ConfigDict(extra="forbid")

    relative_path: str
    normalized_path: str
    size: int
    sha256: str
    mime_guess: str | None
    extension: str
    file_type: str
    permission_bits: str
    modified_time: str | None
    package_classification: PackageClassification
    classification_reason: str
    human_review_status: str
    control_class: str
    approved_purpose: str | None


class SegyInspection(BaseModel):
    """Synthetic SEG-Y audit inspection result."""

    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    trace_count: int
    sample_count: int
    sample_interval_s: float
    inline_min: int
    inline_max: int
    crossline_min: int
    crossline_max: int
    duplicate_trace_count: int
    missing_grid_cell_count: int
