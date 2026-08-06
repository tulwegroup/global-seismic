"""Fully defined Phase-0 reconstruction metrics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
from skimage.metrics import structural_similarity

from mvp01.data.zarr_adapter import read_metadata, read_volume_zarr
from mvp01.errors import MetricError
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, resolve_artifact

FloatArray = npt.NDArray[np.float32]
BoolArray = npt.NDArray[np.bool_]

EPSILON = 1e-12


def _masked_vectors(
    reference: FloatArray, prediction: FloatArray, mask: BoolArray
) -> tuple[np.ndarray, np.ndarray]:
    if reference.shape != prediction.shape or reference.shape != mask.shape:
        raise MetricError("Shape mismatch.")
    if not mask.any():
        raise MetricError("Empty mask.")
    ref = reference[mask].astype(np.float64)
    pred = prediction[mask].astype(np.float64)
    finite = np.isfinite(ref) & np.isfinite(pred)
    if not finite.any():
        raise MetricError("All masked prediction values are NaN or non-finite.")
    return ref[finite], pred[finite]


def masked_mae(reference: FloatArray, prediction: FloatArray, mask: BoolArray) -> float:
    """Mean absolute error over finite masked values."""

    ref, pred = _masked_vectors(reference, prediction, mask)
    return float(np.mean(np.abs(pred - ref), dtype=np.float64))


def masked_rmse(reference: FloatArray, prediction: FloatArray, mask: BoolArray) -> float:
    """Root mean square error over finite masked values."""

    ref, pred = _masked_vectors(reference, prediction, mask)
    return float(np.sqrt(np.mean((pred - ref) ** 2, dtype=np.float64)))


def masked_nrmse(reference: FloatArray, prediction: FloatArray, mask: BoolArray) -> float:
    """Normalized RMSE over finite masked values."""

    ref, pred = _masked_vectors(reference, prediction, mask)
    rmse = np.sqrt(np.mean((pred - ref) ** 2, dtype=np.float64))
    denom = np.sqrt(np.mean(ref**2, dtype=np.float64)) + EPSILON
    return float(rmse / denom)


def masked_pearson(reference: FloatArray, prediction: FloatArray, mask: BoolArray) -> float:
    """Pearson correlation over finite masked values."""

    ref, pred = _masked_vectors(reference, prediction, mask)
    if np.var(ref) == 0.0 or np.var(pred) == 0.0:
        if np.array_equal(ref, pred):
            return 1.0
        raise MetricError("Pearson correlation undefined for zero-variance inputs.")
    return float(np.corrcoef(ref, pred)[0, 1])


def spectral_correlation(
    reference: FloatArray,
    prediction: FloatArray,
    mask: BoolArray,
    *,
    sample_interval_s: float,
) -> dict[str, float | int | str]:
    """Average spectral correlation over eligible fully masked traces."""

    if reference.shape != prediction.shape or reference.shape != mask.shape:
        raise MetricError("Shape mismatch.")
    freqs = np.fft.rfftfreq(reference.shape[2], d=sample_interval_s)
    band = (freqs >= 5.0) & (freqs <= 100.0)
    values: list[float] = []
    excluded = 0
    trace_mask = mask.all(axis=2)
    for il, xl in np.argwhere(trace_mask):
        ref_trace = reference[int(il), int(xl), :].astype(np.float64)
        pred_trace = prediction[int(il), int(xl), :].astype(np.float64)
        if not (np.isfinite(ref_trace).all() and np.isfinite(pred_trace).all()):
            excluded += 1
            continue
        ref_spec = np.abs(np.fft.rfft(ref_trace))[band]
        pred_spec = np.abs(np.fft.rfft(pred_trace))[band]
        ref_norm = ref_spec / (np.linalg.norm(ref_spec) + EPSILON)
        pred_norm = pred_spec / (np.linalg.norm(pred_spec) + EPSILON)
        if np.var(ref_norm) == 0.0 or np.var(pred_norm) == 0.0:
            excluded += 1
            continue
        values.append(float(np.corrcoef(ref_norm, pred_norm)[0, 1]))
    if not values:
        raise MetricError("No eligible traces for spectral correlation.")
    return {
        "value": float(np.mean(values)),
        "frequency_min_hz": 5,
        "frequency_max_hz": 100,
        "traces_used": len(values),
        "traces_excluded": excluded,
        "aggregation": "mean",
    }


def slice_wise_ssim(
    reference: FloatArray, prediction: FloatArray, mask: BoolArray
) -> dict[str, float | int | str]:
    """Average SSIM over crossline slices included in the gap mask."""

    if reference.shape != prediction.shape or reference.shape != mask.shape:
        raise MetricError("Shape mismatch.")
    values: list[float] = []
    for xl in np.where(mask.any(axis=(0, 2)))[0]:
        ref_slice = reference[:, int(xl), :].astype(np.float64)
        pred_slice = prediction[:, int(xl), :].astype(np.float64)
        finite = np.isfinite(ref_slice) & np.isfinite(pred_slice)
        if not finite.all():
            continue
        data_range = float(np.max(ref_slice) - np.min(ref_slice))
        if data_range == 0.0:
            raise MetricError("SSIM undefined for zero data range.")
        min_extent = min(ref_slice.shape)
        win_size = min(7, min_extent if min_extent % 2 == 1 else min_extent - 1)
        if win_size < 3:
            raise MetricError("SSIM undefined for slices smaller than 3 samples.")
        ssim_value = cast(
            float,
            structural_similarity(  # type: ignore[no-untyped-call]
                ref_slice,
                pred_slice,
                data_range=data_range,
                win_size=win_size,
            ),
        )
        values.append(float(ssim_value))
    if not values:
        raise MetricError("No eligible slices for SSIM.")
    return {"value": float(np.mean(values)), "slices_used": len(values), "aggregation": "mean"}


def evaluate_artifacts(
    reference_artifact_id: str,
    prediction_artifact_id: str,
    mask_artifact_id: str,
) -> str:
    """Evaluate metrics and register a report artifact."""

    reference = resolve_artifact(reference_artifact_id, ArtifactType.REFERENCE_VOLUME)
    prediction = resolve_artifact(prediction_artifact_id, ArtifactType.PREDICTION_VOLUME)
    mask_record = resolve_artifact(mask_artifact_id, ArtifactType.GAP_MASK)
    ref_data, _ = read_volume_zarr(reference.path)
    pred_data, _ = read_volume_zarr(prediction.path)
    mask_data, _ = read_volume_zarr(mask_record.path)
    meta = read_metadata(reference.metadata_path)
    mask = mask_data.astype(bool)
    report: dict[str, Any] = {
        "reference_artifact_id": reference_artifact_id,
        "prediction_artifact_id": prediction_artifact_id,
        "mask_artifact_id": mask_artifact_id,
        "metrics": {
            "masked_mae": masked_mae(
                ref_data.astype(np.float32), pred_data.astype(np.float32), mask
            ),
            "masked_rmse": masked_rmse(
                ref_data.astype(np.float32), pred_data.astype(np.float32), mask
            ),
            "masked_nrmse": masked_nrmse(
                ref_data.astype(np.float32), pred_data.astype(np.float32), mask
            ),
            "masked_pearson": masked_pearson(
                ref_data.astype(np.float32), pred_data.astype(np.float32), mask
            ),
            "spectral_correlation": spectral_correlation(
                ref_data.astype(np.float32),
                pred_data.astype(np.float32),
                mask,
                sample_interval_s=float(meta.spacing[2]),
            ),
            "slice_wise_ssim": slice_wise_ssim(
                ref_data.astype(np.float32), pred_data.astype(np.float32), mask
            ),
        },
    }
    report_id = f"metrics-{prediction_artifact_id}"
    report_path = Path("data/predictions") / f"{report_id}.json"
    metadata_path = Path("data/predictions") / f"{report_id}.metadata.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    metadata = {
        "dataset_id": meta.dataset_id,
        "artifact_id": report_id,
        "artifact_type": "report",
        "created_by": meta.created_by,
        "derivation_category": "D4",
        "license_policy_id": meta.license_policy_id,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True), encoding="utf-8")
    checksum, _ = canonical_sha256(report_path)
    event = append_event(
        operation="metrics.evaluate",
        input_artifact_ids=[reference_artifact_id, prediction_artifact_id, mask_artifact_id],
        output_artifact_ids=[report_id],
        config_paths=[],
        artifact_checksums={report_id: checksum},
        details=report["metrics"],
    )
    append_record(
        artifact_id=report_id,
        dataset_id=meta.dataset_id,
        artifact_type=ArtifactType.REPORT,
        source_type=SourceType.SYNTHETIC,
        control_class=ControlClass.UNRESTRICTED,
        path=report_path,
        metadata_path=metadata_path,
        license_policy_id=meta.license_policy_id,
        derivation_category="D4",
        created_by=meta.created_by,
        provenance_event_id=event.event_id,
    )
    return report_id
