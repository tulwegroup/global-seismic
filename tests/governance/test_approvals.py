from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from mvp01.governance.approvals import validate_gate_approval
from mvp01.governance.models import Gate, GateApproval, ProjectState
from mvp01.provenance.checksums import sha256_file


def _state(record: Path, checksum: str) -> ProjectState:
    approval = GateApproval(
        approved=True,
        approval_date=datetime.now(UTC),
        approved_by=["rights-officer", "principal-investigator"],
        approval_record_path=record,
        approval_record_sha256=checksum,
    )
    return ProjectState(
        schema_version="1.0",
        project_id="mvp-01",
        project_version="0.9",
        gate_a=approval,
        gate_b=GateApproval(
            approved=False,
            approval_date=None,
            approved_by=[],
            approval_record_path=None,
            approval_record_sha256=None,
        ),
    )


def test_gate_a_approval_checksum_validation(isolated_project) -> None:  # type: ignore[no-untyped-def]
    record = Path("configs/gate-a-approval.txt")
    record.write_text("approved externally", encoding="utf-8")
    state = _state(record, sha256_file(record))
    assert validate_gate_approval(state, Gate.GATE_A) == sha256_file(record)
    bad_state = _state(record, "0" * 64)
    with pytest.raises(Exception, match="checksum"):
        validate_gate_approval(bad_state, Gate.GATE_A)


def test_missing_approval_record_invalidates_gate(isolated_project) -> None:  # type: ignore[no-untyped-def]
    state = _state(Path("configs/missing.txt"), "0" * 64)
    with pytest.raises(Exception, match="not readable"):
        validate_gate_approval(state, Gate.GATE_A)


def test_incomplete_approval_metadata_fails_closed(isolated_project) -> None:  # type: ignore[no-untyped-def]
    record = Path("configs/gate-a-approval.txt")
    record.write_text("approved externally", encoding="utf-8")
    state = _state(record, sha256_file(record))
    state.gate_a.approval_date = None
    with pytest.raises(Exception, match="timezone-aware"):
        validate_gate_approval(state, Gate.GATE_A)
    state = _state(record, sha256_file(record))
    state.gate_a.approved_by = ["rights-officer"]
    with pytest.raises(Exception, match="missing roles"):
        validate_gate_approval(state, Gate.GATE_A)
