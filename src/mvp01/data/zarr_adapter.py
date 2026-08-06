"""Zarr v2 volume IO."""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import zarr
from numcodecs import Blosc

from mvp01.data.contracts import LOCAL_SYNTHETIC_CRS, VolumeMetadata
from mvp01.provenance.checksums import canonical_sha256

Array = npt.NDArray[np.float32] | npt.NDArray[np.bool_]


def _coords(
    shape: tuple[int, int, int], spacing: tuple[float, float, float]
) -> dict[str, list[float]]:
    return {
        "inline_m": (np.arange(shape[0], dtype=np.float32) * spacing[0]).astype(float).tolist(),
        "crossline_m": (np.arange(shape[1], dtype=np.float32) * spacing[1]).astype(float).tolist(),
        "time_s": (np.arange(shape[2], dtype=np.float32) * spacing[2]).astype(float).tolist(),
    }


def write_volume_zarr(
    *,
    array: Array,
    artifact_id: str,
    dataset_id: str,
    name: str,
    path: Path,
    metadata_path: Path,
    spacing: tuple[float, float, float],
    origin: tuple[float, float, float],
    data_type: str,
    fill_value: float | bool | None,
    amplitude_status: str,
    license_policy_id: str,
    derivation_category: str,
    created_by: str,
) -> VolumeMetadata:
    """Atomically write a volume and metadata."""

    tmp_path = path.with_name(path.name + ".tmp")
    if tmp_path.exists():
        shutil.rmtree(tmp_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    compressor = Blosc(cname="zstd", clevel=5, shuffle=Blosc.SHUFFLE)
    chunks = tuple(min(dim, chunk) for dim, chunk in zip(array.shape, (16, 16, 32), strict=True))
    root = zarr.open_group(str(tmp_path), mode="w")
    root.create_dataset("volume", data=array, chunks=chunks, compressor=compressor)
    root.attrs["coordinates"] = _coords(
        (array.shape[0], array.shape[1], array.shape[2]),
        spacing,
    )
    root.attrs["dimensions"] = ["inline", "crossline", "time"]
    root.attrs["consolidated_format"] = 1
    zarr.consolidate_metadata(str(tmp_path))
    checksum, manifest = canonical_sha256(tmp_path)
    if path.exists():
        shutil.rmtree(path)
    tmp_path.replace(path)
    if manifest is not None:
        path.with_suffix(path.suffix + ".manifest").write_text(manifest, encoding="utf-8")
    metadata = VolumeMetadata(
        dataset_id=dataset_id,
        artifact_id=artifact_id,
        name=name,
        dimensions=["inline", "crossline", "time"],
        shape=[int(v) for v in array.shape],
        spacing=list(spacing),
        origin=list(origin),
        coordinate_reference=LOCAL_SYNTHETIC_CRS,
        data_type=data_type,  # type: ignore[arg-type]
        fill_value=fill_value,
        amplitude_status=amplitude_status,
        source_checksum_sha256=checksum,
        derivation_category=derivation_category,
        license_policy_id=license_policy_id,
        conversion_version="phase0-zarr-v1",
        created_at=datetime.now(UTC),
        created_by=created_by,
    )
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(metadata.model_dump_json(indent=2), encoding="utf-8")
    return metadata


def read_volume_zarr(path: Path) -> tuple[Array, dict[str, Any]]:
    """Read a Zarr volume and attrs."""

    root = zarr.open_group(str(path), mode="r")
    data = np.asarray(root["volume"][:])
    return data, dict(root.attrs)


def read_metadata(path: Path) -> VolumeMetadata:
    """Read and validate volume metadata."""

    return VolumeMetadata.model_validate(json.loads(path.read_text(encoding="utf-8")))
