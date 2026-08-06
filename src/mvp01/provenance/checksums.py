"""Canonical checksum utilities."""

from __future__ import annotations

import hashlib
from pathlib import Path

EXCLUDED_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}


def sha256_file(path: Path) -> str:
    """Compute SHA-256 over raw file bytes."""

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_directory_manifest(path: Path) -> str:
    """Return a deterministic manifest for a directory artifact."""

    rows: list[str] = []
    for child in sorted(p for p in path.rglob("*") if p.is_file()):
        if child.name in EXCLUDED_NAMES:
            continue
        rel = child.relative_to(path).as_posix()
        rows.append(f"{rel}\t{child.stat().st_size}\t{sha256_file(child)}\n")
    return "".join(rows)


def sha256_directory(path: Path) -> tuple[str, str]:
    """Return directory checksum and canonical manifest text."""

    manifest = canonical_directory_manifest(path)
    return hashlib.sha256(manifest.encode("utf-8")).hexdigest(), manifest


def canonical_sha256(path: Path) -> tuple[str, str | None]:
    """Compute the canonical checksum for a file or directory."""

    if path.is_dir():
        checksum, manifest = sha256_directory(path)
        return checksum, manifest
    return sha256_file(path), None
