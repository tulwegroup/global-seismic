"""Baseline reconstruction interfaces."""

from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel, ConfigDict


class PredictionResult(BaseModel):
    """Result of a baseline prediction."""

    model_config = ConfigDict(extra="forbid")

    prediction_artifact_id: str
    uncertainty_artifact_id: str | None = None
    uncertainty_method: str | None = None


class BaselineInterpolator(ABC):
    """Abstract interface for Phase-0 baselines."""

    @abstractmethod
    def fit(self, observed_artifact_id: str, mask_artifact_id: str) -> None:
        """Fit any state needed by the baseline."""

    @abstractmethod
    def predict(self, observed_artifact_id: str, mask_artifact_id: str) -> PredictionResult:
        """Create a prediction artifact."""
