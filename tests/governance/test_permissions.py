from __future__ import annotations

import os

import pytest

from mvp01.governance.models import Operation
from mvp01.governance.permissions import GateError, check_permission


def test_f3_gate_errors_are_exact(isolated_project) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(GateError) as gate_a:
        check_permission(Operation.DOWNLOAD_F3, caller="test")
    assert gate_a.value.error_code == "GATE_A_REQUIRED"
    assert "GATE_GATE" not in str(gate_a.value)

    with pytest.raises(GateError) as gate_b:
        check_permission(Operation.TRAIN_ON_F3, caller="test")
    assert gate_b.value.error_code == "GATE_B_REQUIRED"


def test_environment_cannot_override_gate_state(
    isolated_project, monkeypatch: pytest.MonkeyPatch
) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setenv("MVP01_ALLOW_F3", "1")
    with pytest.raises(GateError):
        check_permission(Operation.INSPECT_F3, caller="test")
    assert os.environ["MVP01_ALLOW_F3"] == "1"


def test_gate_b_dependency_fails_closed(isolated_project) -> None:  # type: ignore[no-untyped-def]
    state_path = isolated_project / "configs/project_state.yaml"
    text = state_path.read_text(encoding="utf-8").replace(
        "gate_b:\n  approved: false", "gate_b:\n  approved: true"
    )
    state_path.write_text(text, encoding="utf-8")
    with pytest.raises(Exception, match="INVALID_GATE_STATE"):
        check_permission(Operation.TRAIN_ON_F3, caller="test")
