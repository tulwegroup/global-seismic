"""Quarantine helpers."""

from __future__ import annotations

from pathlib import Path


def mark_tree_read_only(root: Path) -> None:
    """Mark a tree read-only after quarantine extraction."""

    for path in root.rglob("*"):
        if path.is_file():
            path.chmod(0o444)
    root.chmod(0o555)
