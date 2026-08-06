"""Nearest-neighbour interpolation baseline."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import numpy.typing as npt

from mvp01.baselines.interface import BaselineInterpolator, PredictionResult
from mvp01.data.zarr_adapter import read_metadata, read_volume_zarr, write_volume_zarr
from mvp01.errors import UnsupportedUncertaintyError
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, resolve_artifact

FloatArray = npt.NDArray[np.float32]


def nearest_interpolate_array(observed: FloatArray, mask: npt.NDArray[np.bool_]) -> FloatArray:
    """Fill each missing crossline trace from the closest observed trace."""

    prediction = observed.copy()
    x = np.arange(observed.shape[1])
    trace_missing = mask.any(axis=2)
    trace_observed = ~trace_missing
    for il in range(observed.shape[0]):
        known_x = x[trace_observed[il]]
        if len(known_x) == 0:
            continue
        for xl in x[trace_missing[il]]:
            nearest_idx = int(np.argmin(np.abs(known_x - xl)))
            prediction[il, xl, :] = observed[il, known_x[nearest_idx], :]
    return prediction


class NearestInterpolator(BaselineInterpolator):
    """Nearest-neighbour Phase-0 interpolation."""

    version = "nearest-v1"

    def __init__(self, *, uncertainty: bool = False) -> None:
        if uncertainty:
            raise UnsupportedUncertaintyError()

    def fit(self, observed_artifact_id: str, mask_artifact_id: str) -> None:
        resolve_artifact(observed_artifact_id, ArtifactType.OBSERVED_VOLUME)
        resolve_artifact(mask_artifact_id, ArtifactType.GAP_MASK)

    def predict(self, observed_artifact_id: str, mask_artifact_id: str) -> PredictionResult:
        observed_record = resolve_artifact(observed_artifact_id, ArtifactType.OBSERVED_VOLUME)
        mask_record = resolve_artifact(mask_artifact_id, ArtifactType.GAP_MASK)
        observed_data, _ = read_volume_zarr(observed_record.path)
        mask_data, _ = read_volume_zarr(mask_record.path)
        prediction = nearest_interpolate_array(
            observed_data.astype(np.float32), mask_data.astype(bool)
        )
        meta = read_metadata(observed_record.metadata_path)
        prediction_id = observed_artifact_id.replace("observed", "nearest-prediction")
        out_path = Path("data/predictions") / f"{prediction_id}.zarr"
        metadata_path = Path("data/predictions") / f"{prediction_id}.metadata.json"
        write_volume_zarr(
            array=prediction,
            artifact_id=prediction_id,
            dataset_id=meta.dataset_id,
            name=f"Nearest prediction {prediction_id}",
            path=out_path,
            metadata_path=metadata_path,
            spacing=tuple(meta.spacing),  # type: ignore[arg-type]
            origin=tuple(meta.origin),  # type: ignore[arg-type]
            data_type="float32",
            fill_value=np.nan,
            amplitude_status=meta.amplitude_status,
            license_policy_id=meta.license_policy_id,
            derivation_category="D4",
            created_by=meta.created_by,
        )
        checksum, _ = canonical_sha256(out_path)
        event = append_event(
            operation="baseline.nearest",
            input_artifact_ids=[observed_artifact_id, mask_artifact_id],
            output_artifact_ids=[prediction_id],
            config_paths=[],
            artifact_checksums={prediction_id: checksum},
            details={"baseline_name": "nearest", "baseline_version": self.version},
        )
        append_record(
            artifact_id=prediction_id,
            dataset_id=meta.dataset_id,
            artifact_type=ArtifactType.PREDICTION_VOLUME,
            source_type=SourceType.SYNTHETIC,
            control_class=ControlClass.UNRESTRICTED,
            path=out_path,
            metadata_path=metadata_path,
            license_policy_id=meta.license_policy_id,
            derivation_category="D4",
            created_by=meta.created_by,
            provenance_event_id=event.event_id,
        )
        return PredictionResult(prediction_artifact_id=prediction_id)
