"""Gate-A conversion integrity validation."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from mvp01.data.zarr_adapter import read_volume_zarr
from mvp01.gatea.models import GateAError
from mvp01.gatea.segy import read_synthetic_segy_npz


def validate_conversion_exact(segy_path: Path, zarr_path: Path, report_path: Path) -> Path:
    """Validate exact float32 equality between SEG-Y audit data and Zarr."""

    segy_data, _inlines, _crosslines, _sample_interval = read_synthetic_segy_npz(segy_path)
    zarr_data, _attrs = read_volume_zarr(zarr_path)
    if segy_data.shape != zarr_data.shape:
        raise GateAError("Conversion shape mismatch.")
    finite = np.isfinite(segy_data) & np.isfinite(zarr_data)
    mismatches = (segy_data[finite] != zarr_data[finite]).sum()
    nan_mismatches = (np.isnan(segy_data) != np.isnan(zarr_data)).sum()
    max_abs = 0.0
    if finite.any():
        max_abs = float(np.max(np.abs(segy_data[finite] - zarr_data[finite])))
    report = {
        "compared_traces": int(segy_data.shape[0] * segy_data.shape[1]),
        "compared_samples": int(segy_data.size),
        "maximum_absolute_difference": max_abs,
        "mismatch_count": int(mismatches),
        "nan_mask_mismatch_count": int(nan_mismatches),
        "passed": max_abs == 0.0 and int(mismatches) == 0 and int(nan_mismatches) == 0,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    if not report["passed"]:
        raise GateAError("Conversion integrity validation failed.")
    return report_path
