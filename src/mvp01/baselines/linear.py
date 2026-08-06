"""Linear interpolation baseline."""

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


def linear_interpolate_array(
    observed: FloatArray, mask: npt.NDArray[np.bool_]
) -> tuple[FloatArray, int]:
    """Interpolate internal missing crossline samples for each inline/time sample."""

    prediction = observed.copy()
    abstentions = 0
    x = np.arange(observed.shape[1])
    for il in range(observed.shape[0]):
        for t in range(observed.shape[2]):
            line = observed[il, :, t]
            missing = mask[il, :, t]
            known = np.isfinite(line)
            if known.sum() < 2:
                abstentions += int(missing.sum())
                continue
            known_x = x[known]
            internal = missing & (x > known_x.min()) & (x < known_x.max())
            unsupported = missing & ~internal
            if internal.any():
                prediction[il, internal, t] = np.interp(x[internal], known_x, line[known]).astype(
                    np.float32
                )
            abstentions += int(unsupported.sum())
    return prediction, abstentions


class LinearInterpolator(BaselineInterpolator):
    """Linear Phase-0 interpolation along the crossline axis."""

    version = "linear-v1"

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
        prediction, abstentions = linear_interpolate_array(
            observed_data.astype(np.float32),
            mask_data.astype(bool),
        )
        meta = read_metadata(observed_record.metadata_path)
        prediction_id = observed_artifact_id.replace("observed", "linear-prediction")
        out_path = Path("data/predictions") / f"{prediction_id}.zarr"
        metadata_path = Path("data/predictions") / f"{prediction_id}.metadata.json"
        write_volume_zarr(
            array=prediction,
            artifact_id=prediction_id,
            dataset_id=meta.dataset_id,
            name=f"Linear prediction {prediction_id}",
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
            operation="baseline.linear",
            input_artifact_ids=[observed_artifact_id, mask_artifact_id],
            output_artifact_ids=[prediction_id],
            config_paths=[],
            artifact_checksums={prediction_id: checksum},
            details={
                "baseline_name": "linear",
                "baseline_version": self.version,
                "abstention_count": abstentions,
            },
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
