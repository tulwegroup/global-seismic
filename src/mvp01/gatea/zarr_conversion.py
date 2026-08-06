"""Gate-A SEG-Y-to-Zarr conversion for approved audit artifacts."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from mvp01.data.zarr_adapter import write_volume_zarr
from mvp01.gatea.segy import read_synthetic_segy_npz
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event


def convert_synthetic_segy_to_zarr(
    *,
    segy_artifact_id: str,
    segy_path: Path,
    zarr_artifact_id: str,
    output_root: Path,
) -> Path:
    """Convert synthetic SEG-Y audit data to Zarr without normalization."""

    data, _inlines, _crosslines, sample_interval_s = read_synthetic_segy_npz(segy_path)
    zarr_path = output_root / f"{zarr_artifact_id}.zarr"
    metadata_path = output_root / f"{zarr_artifact_id}.metadata.json"
    write_volume_zarr(
        array=data.astype(np.float32),
        artifact_id=zarr_artifact_id,
        dataset_id="f3-gatea-candidate",
        name="Gate-A Zarr candidate",
        path=zarr_path,
        metadata_path=metadata_path,
        spacing=(25.0, 25.0, sample_interval_s),
        origin=(0.0, 0.0, 0.0),
        data_type="float32",
        fill_value=np.nan,
        amplitude_status="source_amplitudes_unchanged",
        license_policy_id="gatea-controlled",
        derivation_category="D0",
        created_by="gatea-custodian",
    )
    checksum, _ = canonical_sha256(zarr_path)
    append_event(
        operation="gatea.convert-zarr",
        input_artifact_ids=[segy_artifact_id],
        output_artifact_ids=[zarr_artifact_id],
        config_paths=[],
        artifact_checksums={zarr_artifact_id: checksum},
        details={"normalization": False, "filtering": False, "resampling": False},
    )
    return zarr_path
