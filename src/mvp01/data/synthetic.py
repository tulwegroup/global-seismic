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
BoolArray = npt.NDArray[np.bool_]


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


def _section(config: dict[str, Any], name: str) -> dict[str, Any]:
    section = config.get(name, {})
    if not isinstance(section, dict):
        raise ValueError(f"{name} must be a mapping.")
    return section


def _feature(config: dict[str, Any], name: str) -> dict[str, Any]:
    scenario = _section(config, "scenario")
    feature = scenario.get(name, {})
    if not isinstance(feature, dict):
        raise ValueError(f"scenario.{name} must be a mapping.")
    return feature


def _enabled(feature: dict[str, Any]) -> bool:
    return bool(feature.get("enabled", False))


def _fold_shift(config: dict[str, Any], il: int, xl: int) -> float:
    fold = _feature(config, "fold")
    if not _enabled(fold):
        return 0.0
    inline_term = (2.0 * np.pi * il) / float(fold["wavelength_inline"])
    crossline_term = (2.0 * np.pi * xl) / float(fold["wavelength_crossline"])
    return float(fold["amplitude_samples"]) * float(np.sin(inline_term + crossline_term))


def _salt_norm(config: dict[str, Any], il: int, xl: int) -> float | None:
    salt = _feature(config, "salt_body")
    if not _enabled(salt):
        return None
    inline_radius = float(salt["radius_inline"])
    crossline_radius = float(salt["radius_crossline"])
    if inline_radius <= 0 or crossline_radius <= 0:
        raise ValueError("Salt radii must be positive.")
    return float(
        ((il - float(salt["center_inline"])) / inline_radius) ** 2
        + ((xl - float(salt["center_crossline"])) / crossline_radius) ** 2
    )


def _salt_rim_shift(config: dict[str, Any], il: int, xl: int) -> float:
    salt = _feature(config, "salt_body")
    norm = _salt_norm(config, il, xl)
    if norm is None:
        return 0.0
    rim_width = float(salt.get("rim_width", 0.25))
    if abs(norm - 1.0) <= rim_width:
        return -float(salt.get("rim_uplift_samples", 0.0))
    return 0.0


def _wedge_bounds(config: dict[str, Any], il: int, xl: int, sample_count: int) -> tuple[int, int]:
    wedge = _feature(config, "stratigraphic_wedge")
    top = round(
        float(wedge["top_sample"])
        + float(wedge.get("inline_top_gradient", 0.0)) * il
        + float(wedge.get("crossline_top_gradient", 0.0)) * xl
    )
    thickness = round(
        float(wedge["thickness_at_origin"])
        + float(wedge.get("inline_thickening", 0.0)) * il
        + float(wedge.get("crossline_thickening", 0.0)) * xl
    )
    clipped_top = min(max(top, 0), sample_count)
    clipped_bottom = min(max(top + max(thickness, 0), 0), sample_count)
    return clipped_top, clipped_bottom


def _apply_salt_attenuation(
    volume: FloatArray, config: dict[str, Any], salt_mask: BoolArray
) -> None:
    salt = _feature(config, "salt_body")
    if not _enabled(salt):
        return
    top = max(int(salt["top_sample"]), 0)
    bottom = min(int(salt["bottom_sample"]), volume.shape[2])
    if bottom <= top:
        raise ValueError("Salt bottom_sample must be greater than top_sample.")
    scale = np.float32(float(salt.get("amplitude_scale", 0.2)))
    volume[salt_mask, top:bottom] *= scale


def _apply_variable_noise(volume: FloatArray, config: dict[str, Any]) -> int:
    noise_zones = _feature(config, "noise_zones")
    zones = noise_zones.get("zones", [])
    if not _enabled(noise_zones) or not isinstance(zones, list):
        return 0
    applied = 0
    for zone in zones:
        if not isinstance(zone, dict):
            raise ValueError("scenario.noise_zones.zones entries must be mappings.")
        il_start, il_stop = (int(value) for value in zone["inline_range"])
        xl_start, xl_stop = (int(value) for value in zone["crossline_range"])
        factor = np.float32(float(zone["amplitude_scale"]))
        volume[
            max(il_start, 0) : min(il_stop, volume.shape[0]),
            max(xl_start, 0) : min(xl_stop, volume.shape[1]),
            :,
        ] *= factor
        applied += 1
    return applied


def generate_truth_layers(config: dict[str, Any]) -> dict[str, BoolArray]:
    """Generate deterministic truth masks for synthetic scenario features."""

    shape = tuple(int(v) for v in config["shape"])
    fault_xl = int(config["fault"]["crossline_index"])
    throw = int(config["fault"]["throw_samples"])
    fault = np.zeros(shape, dtype=bool)
    channel_layer = np.zeros(shape, dtype=bool)
    salt = np.zeros(shape, dtype=bool)
    wedge_layer = np.zeros(shape, dtype=bool)
    for il in range(shape[0]):
        for xl in range(shape[1]):
            shift = throw if xl >= fault_xl else 0
            shift += round(_fold_shift(config, il, xl) + _salt_rim_shift(config, il, xl))
            if xl in {fault_xl - 1, fault_xl}:
                fault[il, xl, :] = True
            dip = config["dipping_reflector"]
            center = round(
                float(dip["base_time"])
                + float(dip["inline_slope"]) * il
                + float(dip["crossline_slope"]) * xl
                + shift
            )
            channel = config["channel"]
            dist = np.hypot(
                il - int(channel["center_inline"]), xl - int(channel["center_crossline"])
            )
            if dist <= float(channel["radius"]):
                top = max(center - 3, 0)
                bottom = min(center + 4, shape[2])
                channel_layer[il, xl, top:bottom] = True
            salt_norm = _salt_norm(config, il, xl)
            salt_config = _feature(config, "salt_body")
            if salt_norm is not None and salt_norm <= 1.0:
                top = max(int(salt_config["top_sample"]), 0)
                bottom = min(int(salt_config["bottom_sample"]), shape[2])
                salt[il, xl, top:bottom] = True
            wedge = _feature(config, "stratigraphic_wedge")
            if _enabled(wedge):
                top, bottom = _wedge_bounds(config, il, xl, shape[2])
                if bottom > top:
                    wedge_layer[il, xl, top:bottom] = True
    return {
        "fault": fault,
        "channel": channel_layer,
        "salt": salt,
        "wedge": wedge_layer,
    }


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
    salt_mask = np.zeros(shape[:2], dtype=bool)
    wedge_mask = np.zeros(shape, dtype=bool)
    for il in range(shape[0]):
        for xl in range(shape[1]):
            shift = throw if xl >= fault_xl else 0
            shift += round(_fold_shift(config, il, xl) + _salt_rim_shift(config, il, xl))
            if xl in {fault_xl - 1, fault_xl}:
                fault_mask[il, xl] = True
            salt_norm = _salt_norm(config, il, xl)
            if salt_norm is not None and salt_norm <= 1.0:
                salt_mask[il, xl] = True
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
            wedge = _feature(config, "stratigraphic_wedge")
            if _enabled(wedge):
                top, bottom = _wedge_bounds(config, il, xl, shape[2])
                if bottom > top:
                    wedge_mask[il, xl, top:bottom] = True
                    volume[il, xl, top:bottom] += np.float32(float(wedge["amplitude"]))
    _apply_salt_attenuation(volume, config, salt_mask)
    noise_zone_count = _apply_variable_noise(volume, config)
    volume += rng.normal(0.0, float(config["noise_std"]), size=shape).astype(np.float32)
    scenario = _section(config, "scenario")
    facts = {
        "fault_mask_non_empty": bool(fault_mask.any()),
        "channel_mask_non_empty": bool(channel_mask.any()),
        "salt_mask_non_empty": bool(salt_mask.any()),
        "wedge_mask_non_empty": bool(wedge_mask.any()),
        "noise_zone_count": noise_zone_count,
        "scenario_kind": str(scenario.get("kind", "generic")),
        "wavelet_length": len(wavelet),
        "wavelet_sum": float(wavelet.sum()),
    }
    return volume.astype(np.float32), facts


def _write_truth_layers(
    *,
    config: dict[str, Any],
    dataset_id: str,
    reference_artifact_id: str,
    created_by: str,
    spacing: tuple[float, float, float],
    origin: tuple[float, float, float],
) -> tuple[list[str], dict[str, str]]:
    truth_layers = generate_truth_layers(config)
    truth_ids: list[str] = []
    checksums: dict[str, str] = {}
    for truth_name, truth_array in truth_layers.items():
        if not truth_array.any():
            continue
        artifact_id = f"{reference_artifact_id}-{truth_name}-truth-v1"
        out_path = Path("data/synthetic") / f"{artifact_id}.zarr"
        metadata_path = Path("data/synthetic") / f"{artifact_id}.metadata.json"
        write_volume_zarr(
            array=truth_array,
            artifact_id=artifact_id,
            dataset_id=dataset_id,
            name=f"{truth_name.title()} truth mask {artifact_id}",
            path=out_path,
            metadata_path=metadata_path,
            spacing=spacing,
            origin=origin,
            data_type="bool",
            fill_value=False,
            amplitude_status="not_applicable",
            license_policy_id="synthetic-phase0",
            derivation_category="D4",
            created_by=created_by,
        )
        checksum, _ = canonical_sha256(out_path)
        truth_ids.append(artifact_id)
        checksums[artifact_id] = checksum
    return truth_ids, checksums


def generate_from_config(config_path: Path, *, include_truth: bool = False) -> str | list[str]:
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
    artifact_checksums = {artifact_id: checksum}
    output_artifact_ids = [artifact_id]
    truth_ids: list[str] = []
    if include_truth:
        truth_ids, truth_checksums = _write_truth_layers(
            config=config,
            dataset_id=dataset_id,
            reference_artifact_id=artifact_id,
            created_by=str(config["created_by"]),
            spacing=tuple(float(v) for v in config["spacing"]),  # type: ignore[arg-type]
            origin=tuple(float(v) for v in config["origin"]),  # type: ignore[arg-type]
        )
        output_artifact_ids.extend(truth_ids)
        artifact_checksums.update(truth_checksums)
    event = append_event(
        operation="synthetic.generate",
        input_artifact_ids=[],
        output_artifact_ids=output_artifact_ids,
        config_paths=[config_path],
        artifact_checksums=artifact_checksums,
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
    for truth_id in truth_ids:
        truth_path = Path("data/synthetic") / f"{truth_id}.zarr"
        truth_metadata_path = Path("data/synthetic") / f"{truth_id}.metadata.json"
        append_record(
            artifact_id=truth_id,
            dataset_id=dataset_id,
            artifact_type=ArtifactType.TRUTH_MASK,
            source_type=SourceType.SYNTHETIC,
            control_class=ControlClass.UNRESTRICTED,
            path=truth_path,
            metadata_path=truth_metadata_path,
            license_policy_id="synthetic-phase0",
            derivation_category="D4",
            created_by=str(config["created_by"]),
            provenance_event_id=event.event_id,
        )
    if include_truth:
        return output_artifact_ids
    return artifact_id
