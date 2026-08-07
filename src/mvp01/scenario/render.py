"""Lightweight diagnostic rendering for synthetic scenarios and artifacts."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mvp01.data.zarr_adapter import read_volume_zarr
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, resolve_artifact


def _slice(data: np.ndarray, axis: str, index: int | None) -> np.ndarray:
    if axis == "inline":
        idx = data.shape[0] // 2 if index is None else index
        return data[idx, :, :].T
    if axis == "crossline":
        idx = data.shape[1] // 2 if index is None else index
        return data[:, idx, :].T
    if axis == "time":
        idx = data.shape[2] // 2 if index is None else index
        return data[:, :, idx].T
    raise ValueError("axis must be inline, crossline or time.")


def render_slice(
    artifact_id: str,
    *,
    axis: str = "inline",
    index: int | None = None,
    overlay_artifact_id: str | None = None,
) -> str:
    """Render and register a PNG slice with an optional truth or mask overlay."""

    artifact = resolve_artifact(artifact_id)
    data, _ = read_volume_zarr(artifact.path)
    image = _slice(data.astype(np.float32), axis, index)
    overlay = None
    if overlay_artifact_id is not None:
        overlay_artifact = resolve_artifact(overlay_artifact_id)
        overlay_data, _ = read_volume_zarr(overlay_artifact.path)
        if overlay_data.shape != data.shape:
            raise ValueError("Overlay shape must match rendered artifact shape.")
        overlay = _slice(overlay_data.astype(bool), axis, index)
    out_dir = Path("data/predictions/rendered")
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"{axis}-{index if index is not None else 'mid'}"
    if overlay_artifact_id:
        suffix += f"-overlay-{overlay_artifact_id}"
    render_id = f"render-{artifact_id}-{suffix}"
    out_path = out_dir / f"{render_id}.png"
    metadata_path = out_dir / f"{render_id}.metadata.json"
    fig, ax = plt.subplots(figsize=(7, 4), dpi=120)
    ax.imshow(image, cmap="gray", aspect="auto")
    if overlay is not None:
        ax.contour(overlay.astype(float), levels=[0.5], colors="red", linewidths=0.8)
    ax.set_title(f"{artifact_id} {axis} slice")
    ax.set_xlabel("sample")
    ax.set_ylabel(axis)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    metadata_path.write_text(
        json.dumps(
            {
                "artifact_id": render_id,
                "source_artifact_id": artifact_id,
                "overlay_artifact_id": overlay_artifact_id,
                "axis": axis,
                "index": index,
                "artifact_type": "rendered_image",
                "derivation_category": "D4",
                "license_policy_id": "synthetic-phase0",
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    checksum, _ = canonical_sha256(out_path)
    event = append_event(
        operation="scenario.render",
        input_artifact_ids=[artifact_id] + ([overlay_artifact_id] if overlay_artifact_id else []),
        output_artifact_ids=[render_id],
        config_paths=[],
        artifact_checksums={render_id: checksum},
        details={"axis": axis, "index": index},
    )
    append_record(
        artifact_id=render_id,
        dataset_id=artifact.dataset_id,
        artifact_type=ArtifactType.RENDERED_IMAGE,
        source_type=SourceType.SYNTHETIC,
        control_class=ControlClass.UNRESTRICTED,
        path=out_path,
        metadata_path=metadata_path,
        license_policy_id="synthetic-phase0",
        derivation_category="D4",
        created_by="scenario.render",
        provenance_event_id=event.event_id,
    )
    return render_id
