"""Deterministic synthetic seismic reference generation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import yaml

from mvp01.governance.models import Operation
from mvp01.governance.permissions import check_permission
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record

from .zarr_adapter import write_volume_zarr

FloatArray = npt.NDArray[np.float32]


def _ricker(points: int, width: float) -> FloatArray:
    x = np.arange(points, dtype=np.float32) - np.float32((points - 1) / 2)
    scaled = (x / np.float32(width)) ** 2
    wavelet = (1.0 - scaled) * np.exp(-0.5 * scaled)
    return wavelet.astype(np.float32)


def _add_wavelet(
    volume: FloatArray, il: int, xl: int, center: int, amp: float, wavelet: FloatArray
) -> None:
    half = len(wavelet) // 2
    for idx, value in enumerate(wavelet):
        sample = center + idx - half
        if 0 <= sample < volume.shape[2]:
            volume[il, xl, sample] += np.float32(amp * value)


def generate_array(config: dict[str, Any]) -> tuple[FloatArray, dict[str, Any]]:
    """Generate a deterministic synthetic seismic volume."""

    shape = tuple(int(v) for v in config["shape"])
    rng = np.random.default_rng(int(config["seed"]))
    volume = np.zeros(shape, dtype=np.float32)
    wavelet = _ricker(15, 3.0)
    fault_xl = int(config["fault"]["crossline_index"])
    throw = int(config["fault"]["throw_samples"])
    fault_mask = np.zeros(shape[:2], dtype=bool)
    channel_mask = np.zeros(shape[:2], dtype=bool)
    for il in range(shape[0]):
        for xl in range(shape[1]):
            shift = throw if xl >= fault_xl else 0
            if xl in {fault_xl - 1, fault_xl}:
                fault_mask[il, xl] = True
            for ridx, sample in enumerate(config["reflector_times"]):
                _add_wavelet(volume, il, xl, int(sample) + shift, 1.0 - ridx * 0.15, wavelet)
            dip = config["dipping_reflector"]
            center = round(
                float(dip["base_time"])
                + float(dip["inline_slope"]) * il
                + float(dip["crossline_slope"]) * xl
                + shift
            )
            _add_wavelet(volume, il, xl, center, -0.8, wavelet)
            channel = config["channel"]
            dist = np.hypot(
                il - int(channel["center_inline"]), xl - int(channel["center_crossline"])
            )
            if dist <= float(channel["radius"]):
                channel_mask[il, xl] = True
                top = max(center - 3, 0)
                bottom = min(center + 4, shape[2])
                volume[il, xl, top:bottom] *= np.float32(0.55)
    volume += rng.normal(0.0, float(config["noise_std"]), size=shape).astype(np.float32)
    facts = {
        "fault_mask_non_empty": bool(fault_mask.any()),
        "channel_mask_non_empty": bool(channel_mask.any()),
        "wavelet_length": len(wavelet),
        "wavelet_sum": float(wavelet.sum()),
    }
    return volume.astype(np.float32), facts


def generate_from_config(config_path: Path) -> str:
    """Generate, register and provenance a synthetic reference artifact."""

    check_permission(Operation.USE_SYNTHETIC, caller="synthetic.generate")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    artifact_id = str(config["artifact_id"])
    dataset_id = str(config["dataset_id"])
    volume, facts = generate_array(config)
    out_path = Path("data/synthetic") / f"{artifact_id}.zarr"
    metadata_path = Path("data/synthetic") / f"{artifact_id}.metadata.json"
    write_volume_zarr(
        array=volume,
        artifact_id=artifact_id,
        dataset_id=dataset_id,
        name=str(config["name"]),
        path=out_path,
        metadata_path=metadata_path,
        spacing=tuple(float(v) for v in config["spacing"]),  # type: ignore[arg-type]
        origin=tuple(float(v) for v in config["origin"]),  # type: ignore[arg-type]
        data_type="float32",
        fill_value=None,
        amplitude_status="synthetic_relative",
        license_policy_id="synthetic-phase0",
        derivation_category="D4",
        created_by=str(config["created_by"]),
    )
    checksum, _ = canonical_sha256(out_path)
    event = append_event(
        operation="synthetic.generate",
        input_artifact_ids=[],
        output_artifact_ids=[artifact_id],
        config_paths=[config_path],
        artifact_checksums={artifact_id: checksum},
        details=facts,
    )
    append_record(
        artifact_id=artifact_id,
        dataset_id=dataset_id,
        artifact_type=ArtifactType.REFERENCE_VOLUME,
        source_type=SourceType.SYNTHETIC,
        control_class=ControlClass.UNRESTRICTED,
        path=out_path,
        metadata_path=metadata_path,
        license_policy_id="synthetic-phase0",
        derivation_category="D4",
        created_by=str(config["created_by"]),
        provenance_event_id=event.event_id,
    )
    return artifact_id
