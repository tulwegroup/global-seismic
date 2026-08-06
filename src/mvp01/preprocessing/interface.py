"""Preprocessing interface stubs."""

from __future__ import annotations

from typing import Protocol


class Preprocessor(Protocol):
    """Typed preprocessing interface for future approved work."""

    def apply(self, artifact_id: str) -> str:
        """Apply preprocessing to a registered artifact."""
