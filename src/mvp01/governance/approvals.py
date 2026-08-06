"""Approval-record validation."""

from __future__ import annotations

from pathlib import Path

from mvp01.errors import ValidationError
from mvp01.governance.models import Gate, GateApproval, ProjectState
from mvp01.provenance.checksums import sha256_file

REQUIRED_ROLES: dict[Gate, set[str]] = {
    Gate.GATE_A: {"rights-officer", "principal-investigator"},
    Gate.GATE_B: {"rights-officer", "principal-investigator", "science-lead"},
}


def _validate_one(gate: Gate, approval: GateApproval) -> str:
    if not approval.approved:
        raise ValidationError(f"{gate.value} is not approved.")
    if approval.approval_date is None or approval.approval_date.tzinfo is None:
        raise ValidationError(f"{gate.value} approval_date must be timezone-aware.")
    missing_roles = REQUIRED_ROLES[gate] - set(approval.approved_by)
    if missing_roles:
        raise ValidationError(f"{gate.value} approval missing roles: {sorted(missing_roles)}")
    if approval.approval_record_path is None:
        raise ValidationError(f"{gate.value} approval record is missing.")
    record_path = Path(approval.approval_record_path)
    if not record_path.exists() or not record_path.is_file():
        raise ValidationError(f"{gate.value} approval record is not readable.")
    actual = sha256_file(record_path)
    if approval.approval_record_sha256 != actual:
        raise ValidationError(f"{gate.value} approval checksum mismatch.")
    return actual


def validate_gate_approval(state: ProjectState, gate: Gate) -> str:
    """Validate a gate and return its approval-record checksum."""

    if gate is Gate.GATE_B and not state.gate_a.approved:
        raise ValidationError(
            "INVALID_GATE_STATE: Gate B cannot be approved unless Gate A is approved."
        )
    if gate is Gate.GATE_A:
        return _validate_one(gate, state.gate_a)
    _validate_one(Gate.GATE_A, state.gate_a)
    return _validate_one(gate, state.gate_b)
