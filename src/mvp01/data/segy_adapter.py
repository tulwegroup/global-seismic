"""SEG-Y adapter interfaces. F3 concrete intake is deferred."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from mvp01.errors import PhaseNotImplementedError
from mvp01.governance.models import Operation
from mvp01.governance.permissions import check_permission
from mvp01.registry.models import ArtifactRecord


@dataclass(frozen=True)
class SegyMetadata:
    """Minimal SEG-Y metadata placeholder."""

    trace_count: int
    sample_count: int


class SegyAdapter(Protocol):
    """Generic SEG-Y adapter interface."""

    def inspect(self, artifact_id: str) -> SegyMetadata:
        """Inspect a registered SEG-Y artifact."""

    def convert_to_zarr(self, artifact_id: str, output_artifact_id: str) -> ArtifactRecord:
        """Convert a registered SEG-Y artifact to Zarr."""


class F3SegyAdapter:
    """F3 SEG-Y/CBVS intake belongs to Gate-A tooling and is not implemented."""

    def inspect(self, artifact_id: str) -> SegyMetadata:
        check_permission(Operation.INSPECT_F3, caller="f3.segy.inspect")
        raise PhaseNotImplementedError("F3 SEG-Y/CBVS intake belongs to Gate-A tooling.")

    def convert_to_zarr(self, artifact_id: str, output_artifact_id: str) -> ArtifactRecord:
        check_permission(Operation.CONVERT_F3, caller="f3.segy.convert")
        raise PhaseNotImplementedError("F3 SEG-Y/CBVS intake belongs to Gate-A tooling.")
