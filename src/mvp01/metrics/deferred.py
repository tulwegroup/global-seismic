"""Deferred metric interfaces."""

from __future__ import annotations


class DeferredMetric:
    """Implementation requires the frozen ISHB-01 protocol."""

    name = "deferred"

    def compute(self) -> float:
        """Deferred metric computation."""

        raise NotImplementedError(f"{self.name} requires the frozen ISHB-01 protocol.")


class FaultPreservationMetric(DeferredMetric):
    """Fault preservation requires the frozen ISHB-01 protocol."""

    name = "fault_preservation"


class FalseReflectorRateMetric(DeferredMetric):
    """False-reflector rate requires the frozen ISHB-01 protocol."""

    name = "false_reflector_rate"


class HorizonContinuityMetric(DeferredMetric):
    """Horizon continuity requires the frozen ISHB-01 protocol."""

    name = "horizon_continuity"


class PredictionIntervalCoverageMetric(DeferredMetric):
    """Prediction interval coverage requires calibrated uncertainty protocol."""

    name = "prediction_interval_coverage"


class RegressionCalibrationMetric(DeferredMetric):
    """Regression calibration requires calibrated uncertainty protocol."""

    name = "regression_calibration"


class SelectivePredictionMetric(DeferredMetric):
    """Selective prediction requires the frozen ISHB-01 protocol."""

    name = "selective_prediction"


class FinalCompositeEndpointMetric(DeferredMetric):
    """The final composite endpoint requires the frozen ISHB-01 protocol."""

    name = "final_composite_endpoint"
