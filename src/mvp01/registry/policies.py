"""Artifact registration and use policies."""

from __future__ import annotations

from pathlib import Path

from mvp01.errors import ArtifactError
from mvp01.governance.models import Operation
from mvp01.governance.permissions import check_permission
from mvp01.registry.models import ControlClass, SourceType


def _approved_roots() -> tuple[Path, Path]:
    return Path("data").resolve(), Path("configs").resolve()


def validate_under_approved_root(path: Path) -> None:
    """Ensure direct registration paths stay in approved local roots."""

    resolved = path.resolve()
    if not any(resolved == root or root in resolved.parents for root in _approved_roots()):
        raise ArtifactError(f"Path is outside approved roots: {path}")


def enforce_registration_policy(source_type: SourceType, control_class: ControlClass) -> None:
    """Phase-0 registration policy."""

    if source_type is SourceType.SYNTHETIC and control_class is ControlClass.UNRESTRICTED:
        check_permission(Operation.REGISTER_UNRESTRICTED_ARTIFACT, caller="artifact.register")
        return
    if source_type is SourceType.F3:
        check_permission(Operation.DOWNLOAD_F3, caller="artifact.register")
    raise ArtifactError("Phase 0 permits only synthetic unrestricted artifact registration.")


def enforce_use_policy(source_type: SourceType, control_class: ControlClass) -> None:
    """Refuse artifacts that are unknown, quarantined, prohibited or controlled."""

    if source_type is SourceType.UNKNOWN:
        raise ArtifactError("UNKNOWN artifacts cannot be used for computation.")
    if control_class in {ControlClass.QUARANTINED, ControlClass.PROHIBITED}:
        raise ArtifactError(f"{control_class.value} artifacts cannot be used for computation.")
    if source_type is SourceType.F3 or control_class is not ControlClass.UNRESTRICTED:
        raise ArtifactError("Controlled artifacts cannot be used in Phase 0 computations.")
