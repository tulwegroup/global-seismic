"""CBVS inspection record registration."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

from mvp01.gatea.models import GateAError
from mvp01.provenance.checksums import sha256_file
from mvp01.provenance.ledger import append_event


class CbvsInspectionRecord(BaseModel):
    """Custodian-produced CBVS inspection record."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str
    source_artifact_id: str
    inspected_by: str
    opendtect_version: str
    reference_volume_name: str
    notes: str


def register_cbvs_inspection(record_path: Path) -> CbvsInspectionRecord:
    """Register a CBVS inspection record without parsing CBVS."""

    record = CbvsInspectionRecord.model_validate(
        yaml.safe_load(record_path.read_text(encoding="utf-8"))
    )
    if record.schema_version != "1.0":
        raise GateAError("Unsupported CBVS inspection schema version.")
    append_event(
        operation="gatea.register-cbvs-inspection",
        input_artifact_ids=[record.source_artifact_id],
        output_artifact_ids=["cbvs_inspection"],
        config_paths=[record_path],
        artifact_checksums={"cbvs_inspection": sha256_file(record_path)},
        details=record.model_dump(),
    )
    return record
