"""Permission checks and decorators."""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import ParamSpec, TypeVar

from mvp01.governance.approvals import validate_gate_approval
from mvp01.governance.audit import append_audit_event
from mvp01.governance.gates import load_and_validate_project_state, project_state_checksum
from mvp01.governance.models import Gate, Operation

P = ParamSpec("P")
R = TypeVar("R")

UNRESTRICTED_OPERATIONS = {
    Operation.USE_SYNTHETIC,
    Operation.REGISTER_UNRESTRICTED_ARTIFACT,
    Operation.VALIDATE_UNRESTRICTED_ARTIFACT,
}

_OPERATION_GATE: dict[Operation, Gate] = {
    Operation.DOWNLOAD_F3: Gate.GATE_A,
    Operation.INSPECT_F3: Gate.GATE_A,
    Operation.CONVERT_F3: Gate.GATE_A,
    Operation.TRAIN_ON_F3: Gate.GATE_B,
    Operation.FIT_BASELINES_ON_F3: Gate.GATE_B,
    Operation.PARTITION_F3: Gate.GATE_B,
    Operation.PREPROCESS_F3: Gate.GATE_B,
    Operation.PUBLISH_F3_DERIVATIVES: Gate.GATE_B,
}


class GateError(PermissionError):
    """Raised when an operation requires an unapproved or invalid gate."""

    def __init__(self, operation: Operation, required_gate: Gate) -> None:
        self.operation = operation
        self.required_gate = required_gate
        self.error_code = f"{required_gate.name}_REQUIRED"
        super().__init__(
            f"{self.error_code}: Operation '{operation.value}' is prohibited because "
            f"{required_gate.value} is not approved or its approval record is invalid."
        )


def check_permission(operation: Operation, *, caller: str = "python") -> None:
    """Fail-closed permission check for an operation."""

    state = load_and_validate_project_state()
    state_checksum = project_state_checksum()
    if operation in UNRESTRICTED_OPERATIONS:
        append_audit_event(
            operation=operation,
            allowed=True,
            gate=None,
            project_state_checksum=state_checksum,
            approval_record_checksum=None,
            caller=caller,
            denial_reason=None,
        )
        return
    required_gate = _OPERATION_GATE[operation]
    try:
        approval_checksum = validate_gate_approval(state=state, gate=required_gate)
    except Exception as exc:
        append_audit_event(
            operation=operation,
            allowed=False,
            gate=required_gate,
            project_state_checksum=state_checksum,
            approval_record_checksum=None,
            caller=caller,
            denial_reason=str(exc),
        )
        raise GateError(operation, required_gate) from exc
    append_audit_event(
        operation=operation,
        allowed=True,
        gate=required_gate,
        project_state_checksum=state_checksum,
        approval_record_checksum=approval_checksum,
        caller=caller,
        denial_reason=None,
    )


def require(operation: Operation) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorate a sync function with a permission check."""

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            check_permission(operation, caller=f"{func.__module__}.{func.__name__}")
            return func(*args, **kwargs)

        return wrapper

    return decorator
