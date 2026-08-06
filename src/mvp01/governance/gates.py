"""Project-state loading and structural validation."""

from __future__ import annotations

from pathlib import Path

import yaml

from mvp01.errors import ValidationError
from mvp01.governance.models import ProjectState
from mvp01.provenance.checksums import sha256_file

PROJECT_STATE_PATH = Path("configs/project_state.yaml")


def project_state_checksum(path: Path = PROJECT_STATE_PATH) -> str:
    """Return the raw checksum of the project-state file."""

    return sha256_file(path)


def load_project_state(path: Path = PROJECT_STATE_PATH) -> ProjectState:
    """Load project state without approving or modifying it."""

    if not path.exists():
        raise ValidationError("Project state file is missing.")
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return ProjectState.model_validate(raw)


def load_and_validate_project_state(path: Path = PROJECT_STATE_PATH) -> ProjectState:
    """Load project state and enforce fail-closed gate dependency rules."""

    state = load_project_state(path)
    if state.gate_b.approved and not state.gate_a.approved:
        raise ValidationError(
            "INVALID_GATE_STATE: Gate B cannot be approved unless Gate A is approved."
        )
    return state
