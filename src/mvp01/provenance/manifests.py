"""Manifest helpers for directory artifacts."""

from __future__ import annotations

from pathlib import Path


def write_manifest(path: Path, manifest_text: str) -> Path:
    """Write a canonical manifest beside an artifact directory."""

    manifest_path = path.with_suffix(path.suffix + ".manifest")
    manifest_path.write_text(manifest_text, encoding="utf-8")
    return manifest_path
