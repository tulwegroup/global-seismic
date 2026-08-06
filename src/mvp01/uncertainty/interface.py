"""Uncertainty interfaces."""

from __future__ import annotations


class PredictiveUncertainty:
    """Calibrated uncertainty requires the frozen ISHB-01 protocol."""

    def estimate(self, prediction_artifact_id: str) -> str:
        """Deferred uncertainty estimation."""

        raise NotImplementedError("Calibrated uncertainty requires the frozen ISHB-01 protocol.")
