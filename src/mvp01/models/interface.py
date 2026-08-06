"""Model interface stubs for deferred model work."""

from __future__ import annotations

from typing import Protocol


class ReconstructionModel(Protocol):
    """Future reconstruction model interface."""

    def predict(self, observed_artifact_id: str, mask_artifact_id: str) -> str:
        """Create a prediction artifact from registered inputs."""
