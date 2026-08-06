"""Controlled exception types used by the Phase-0 scaffold."""

from __future__ import annotations


class Mvp01Error(RuntimeError):
    """Base controlled application error."""


class ValidationError(Mvp01Error):
    """Raised when fail-closed validation rejects an input."""


class ArtifactError(Mvp01Error):
    """Raised when an artifact cannot be safely used."""


class MetricError(Mvp01Error):
    """Raised when a metric is mathematically undefined."""


class UnsupportedUncertaintyError(Mvp01Error):
    """Raised when a baseline is asked to invent uncertainty."""

    def __init__(self) -> None:
        super().__init__("UNCERTAINTY_NOT_SUPPORTED")


class PhaseNotImplementedError(Mvp01Error):
    """Raised for authorized but deferred Phase-0 work."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"PHASE_NOT_IMPLEMENTED: {detail}")
