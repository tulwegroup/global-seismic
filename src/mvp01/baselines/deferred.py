"""Deferred reconstruction methods."""

from __future__ import annotations

from mvp01.baselines.interface import BaselineInterpolator, PredictionResult


class _DeferredBaseline(BaselineInterpolator):
    """Implementation requires the frozen ISHB-01 protocol."""

    method_name = "deferred"

    def fit(self, observed_artifact_id: str, mask_artifact_id: str) -> None:
        raise NotImplementedError(f"{self.method_name} requires the frozen ISHB-01 protocol.")

    def predict(self, observed_artifact_id: str, mask_artifact_id: str) -> PredictionResult:
        raise NotImplementedError(f"{self.method_name} requires the frozen ISHB-01 protocol.")


class PocsInterpolator(_DeferredBaseline):
    """POCS reconstruction requires the frozen ISHB-01 protocol."""

    method_name = "pocs"


class FxInterpolator(_DeferredBaseline):
    """f-x interpolation requires the frozen ISHB-01 protocol."""

    method_name = "fx"


class MssaInterpolator(_DeferredBaseline):
    """MSSA reconstruction requires the frozen ISHB-01 protocol."""

    method_name = "mssa"


class CurveletInterpolator(_DeferredBaseline):
    """Curvelet reconstruction requires the frozen ISHB-01 protocol."""

    method_name = "curvelet"


class KrigingInterpolator(_DeferredBaseline):
    """Kriging reconstruction requires the frozen ISHB-01 protocol."""

    method_name = "kriging"
