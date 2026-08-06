"""Synthetic SEG-Y audit tooling for Gate-A tests and records."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import numpy.typing as npt
import yaml
from pydantic import BaseModel, ConfigDict

from mvp01.gatea.models import GateAError, SegyInspection
from mvp01.provenance.checksums import sha256_file
from mvp01.provenance.ledger import append_event

FloatArray = npt.NDArray[np.float32]


class SegyExportRecord(BaseModel):
    """Custodian-produced SEG-Y export evidence record."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str
    source_artifact_id: str
    segy_artifact_id: str
    exported_by: str
    opendtect_version: str
    export_settings: dict[str, str]


def register_segy_export(segy_file: Path, record_path: Path) -> SegyExportRecord:
    """Register a custodian SEG-Y audit export record."""

    if not segy_file.exists():
        raise GateAError("SEG-Y audit file is missing.")
    record = SegyExportRecord.model_validate(
        yaml.safe_load(record_path.read_text(encoding="utf-8"))
    )
    if record.schema_version != "1.0":
        raise GateAError("Unsupported SEG-Y export schema version.")
    append_event(
        operation="gatea.register-segy-export",
        input_artifact_ids=[record.source_artifact_id],
        output_artifact_ids=[record.segy_artifact_id],
        config_paths=[record_path],
        artifact_checksums={record.segy_artifact_id: sha256_file(segy_file)},
        details=record.model_dump(),
    )
    return record


def write_synthetic_segy_npz(
    path: Path, data: FloatArray, sample_interval_s: float = 0.004
) -> None:
    """Write a deterministic synthetic SEG-Y stand-in for offline tooling tests."""

    inlines = np.arange(data.shape[0], dtype=np.int32)
    crosslines = np.arange(data.shape[1], dtype=np.int32)
    np.savez(
        path,
        data=data.astype(np.float32),
        inlines=inlines,
        crosslines=crosslines,
        sample_interval_s=np.float32(sample_interval_s),
    )


def read_synthetic_segy_npz(
    path: Path,
) -> tuple[FloatArray, npt.NDArray[np.int32], npt.NDArray[np.int32], float]:
    """Read the synthetic SEG-Y stand-in."""

    with np.load(path) as payload:
        data = payload["data"].astype(np.float32)
        if not np.isfinite(data).all():
            raise GateAError("SEG-Y contains infinite or non-finite values.")
        return (
            data,
            payload["inlines"].astype(np.int32),
            payload["crosslines"].astype(np.int32),
            float(payload["sample_interval_s"]),
        )


def inspect_synthetic_segy(artifact_id: str, segy_path: Path, report_path: Path) -> SegyInspection:
    """Inspect synthetic SEG-Y geometry without sorting or interpolation."""

    data, inlines, crosslines, sample_interval_s = read_synthetic_segy_npz(segy_path)
    expected = data.shape[0] * data.shape[1]
    trace_count = expected
    duplicate_count = trace_count - len({(int(il), int(xl)) for il in inlines for xl in crosslines})
    inspection = SegyInspection(
        artifact_id=artifact_id,
        trace_count=trace_count,
        sample_count=int(data.shape[2]),
        sample_interval_s=sample_interval_s,
        inline_min=int(inlines.min()),
        inline_max=int(inlines.max()),
        crossline_min=int(crosslines.min()),
        crossline_max=int(crosslines.max()),
        duplicate_trace_count=max(duplicate_count, 0),
        missing_grid_cell_count=0,
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(inspection.model_dump(), indent=2, sort_keys=True), encoding="utf-8"
    )
    return inspection
