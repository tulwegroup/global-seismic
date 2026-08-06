"""Deterministic gap-mask generation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import numpy.typing as npt
import yaml

from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, resolve_artifact

from .zarr_adapter import read_metadata, read_volume_zarr, write_volume_zarr

BoolArray = npt.NDArray[np.bool_]


def create_gap_mask(
    shape: tuple[int, int, int], *, width: int, count: int, border: int, seed: int
) -> BoolArray:
    """Create deterministic non-overlapping contiguous crossline gaps."""

    rng = np.random.default_rng(seed)
    valid = list(range(border, shape[1] - border - width + 1))
    starts: list[int] = []
    while len(starts) < count and valid:
        start = int(rng.choice(valid))
        starts.append(start)
        valid = [v for v in valid if v + width <= start or start + width <= v]
    if len(starts) != count:
        raise ValueError("Could not place requested non-overlapping gaps.")
    mask = np.zeros(shape, dtype=bool)
    for start in sorted(starts):
        mask[:, start : start + width, :] = True
    return mask


def create_mask(reference_artifact_id: str, config_path: Path) -> list[str]:
    """Create and register configured masks for a reference artifact."""

    reference = resolve_artifact(reference_artifact_id, ArtifactType.REFERENCE_VOLUME)
    metadata = read_metadata(reference.metadata_path)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    created: list[str] = []
    for item in config["masks"]:
        mask_id = str(item["artifact_id"])
        mask = create_gap_mask(
            tuple(metadata.shape),  # type: ignore[arg-type]
            width=int(item["width"]),
            count=int(item["count"]),
            border=int(item["border"]),
            seed=int(item["seed"]),
        )
        out_path = Path("data/synthetic") / f"{mask_id}.zarr"
        metadata_path = Path("data/synthetic") / f"{mask_id}.metadata.json"
        write_volume_zarr(
            array=mask,
            artifact_id=mask_id,
            dataset_id=metadata.dataset_id,
            name=f"Gap mask {mask_id}",
            path=out_path,
            metadata_path=metadata_path,
            spacing=tuple(metadata.spacing),  # type: ignore[arg-type]
            origin=tuple(metadata.origin),  # type: ignore[arg-type]
            data_type="bool",
            fill_value=False,
            amplitude_status="not_applicable",
            license_policy_id=metadata.license_policy_id,
            derivation_category="D4",
            created_by=str(item["created_by"]),
        )
        checksum, _ = canonical_sha256(out_path)
        event = append_event(
            operation="benchmark.create-mask",
            input_artifact_ids=[reference_artifact_id],
            output_artifact_ids=[mask_id],
            config_paths=[config_path],
            artifact_checksums={mask_id: checksum},
            details={"width": int(item["width"]), "count": int(item["count"])},
        )
        append_record(
            artifact_id=mask_id,
            dataset_id=metadata.dataset_id,
            artifact_type=ArtifactType.GAP_MASK,
            source_type=SourceType.SYNTHETIC,
            control_class=ControlClass.UNRESTRICTED,
            path=out_path,
            metadata_path=metadata_path,
            license_policy_id=metadata.license_policy_id,
            derivation_category="D4",
            created_by=str(item["created_by"]),
            provenance_event_id=event.event_id,
        )
        created.append(mask_id)
    return created


def apply_mask(reference_artifact_id: str, mask_artifact_id: str) -> str:
    """Create an observed artifact by applying a gap mask."""

    reference = resolve_artifact(reference_artifact_id, ArtifactType.REFERENCE_VOLUME)
    mask_record = resolve_artifact(mask_artifact_id, ArtifactType.GAP_MASK)
    ref_data, _ = read_volume_zarr(reference.path)
    mask_data, _ = read_volume_zarr(mask_record.path)
    if ref_data.shape != mask_data.shape:
        raise ValueError("Mask shape must match reference shape.")
    observed = ref_data.astype(np.float32).copy()
    observed[mask_data.astype(bool)] = np.nan
    observed_id = mask_artifact_id.replace("gap-mask", "observed")
    ref_meta = read_metadata(reference.metadata_path)
    out_path = Path("data/synthetic") / f"{observed_id}.zarr"
    metadata_path = Path("data/synthetic") / f"{observed_id}.metadata.json"
    write_volume_zarr(
        array=observed,
        artifact_id=observed_id,
        dataset_id=ref_meta.dataset_id,
        name=f"Observed volume {observed_id}",
        path=out_path,
        metadata_path=metadata_path,
        spacing=tuple(ref_meta.spacing),  # type: ignore[arg-type]
        origin=tuple(ref_meta.origin),  # type: ignore[arg-type]
        data_type="float32",
        fill_value=np.nan,
        amplitude_status=ref_meta.amplitude_status,
        license_policy_id=ref_meta.license_policy_id,
        derivation_category="D4",
        created_by=ref_meta.created_by,
    )
    checksum, _ = canonical_sha256(out_path)
    event = append_event(
        operation="benchmark.apply-mask",
        input_artifact_ids=[reference_artifact_id, mask_artifact_id],
        output_artifact_ids=[observed_id],
        config_paths=[],
        artifact_checksums={observed_id: checksum},
        details={"nan_count": int(np.isnan(observed).sum())},
    )
    append_record(
        artifact_id=observed_id,
        dataset_id=ref_meta.dataset_id,
        artifact_type=ArtifactType.OBSERVED_VOLUME,
        source_type=SourceType.SYNTHETIC,
        control_class=ControlClass.UNRESTRICTED,
        path=out_path,
        metadata_path=metadata_path,
        license_policy_id=ref_meta.license_policy_id,
        derivation_category="D4",
        created_by=ref_meta.created_by,
        provenance_event_id=event.event_id,
    )
    return observed_id
