"""Gate-A approval validation."""

from __future__ import annotations

import os
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import yaml

from mvp01.gatea.models import GateAApproval, GateAError
from mvp01.governance.models import Operation
from mvp01.provenance.checksums import sha256_file


def _resolve_controlled_path(root: Path, value: Path) -> Path:
    path = value if value.is_absolute() else root / value
    resolved = path.resolve()
    if root.resolve() not in resolved.parents and resolved != root.resolve():
        raise GateAError(f"Evidence path escapes GATEA_ROOT: {value}")
    return resolved


def load_gatea_approval(root: Path) -> GateAApproval:
    """Load the external Gate-A approval YAML."""

    path = root / "approval" / "gate_a_approval.yaml"
    if not path.exists():
        raise GateAError("GATE_A_NOT_APPROVED: Missing Gate-A approval record.")
    return GateAApproval.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def _check_file(root: Path, path: Path, expected_sha256: str) -> None:
    resolved = _resolve_controlled_path(root, path)
    if not resolved.exists() or not resolved.is_file():
        raise GateAError(f"Evidence file is missing: {path}")
    if sha256_file(resolved) != expected_sha256:
        raise GateAError(f"Evidence checksum mismatch: {path}")


def validate_gatea_approval(
    *,
    root: Path,
    operation: Operation,
    dataset_id: str | None = None,
    url: str | None = None,
    operator_id: str | None = None,
    now: datetime | None = None,
) -> GateAApproval:
    """Validate Gate-A approval for one controlled operation."""

    approval = load_gatea_approval(root)
    clock = now or datetime.now(UTC)
    operator = (
        operator_id or os.environ.get("MVP01_OPERATOR_ID") or os.environ.get("USERNAME") or ""
    )
    if not approval.approved:
        raise GateAError("GATE_A_NOT_APPROVED: Approval is false.")
    if approval.gate != "gate_a":
        raise GateAError("Gate-A approval record has wrong gate.")
    if approval.project_id != "mvp-01":
        raise GateAError("Gate-A approval record has wrong project_id.")
    if approval.effective_at > clock:
        raise GateAError("Gate-A approval is not yet effective.")
    if approval.expires_at <= clock:
        raise GateAError("Gate-A approval has expired.")
    required_roles = {
        approval.signatories.rights_reviewer.role,
        approval.signatories.project_lead.role,
        approval.signatories.data_custodian.role,
    }
    if {"Legal/Rights Reviewer", "Project Lead", "Data Custodian"} - required_roles:
        raise GateAError("Gate-A approval is missing required roles.")
    if operation not in approval.authorized_operations:
        raise GateAError(f"Operation is not authorized by Gate A: {operation.value}")
    if operation.value in approval.prohibited_operations:
        raise GateAError(f"Operation is prohibited by Gate A: {operation.value}")
    if dataset_id is not None and dataset_id != approval.dataset.dataset_id:
        raise GateAError("Dataset differs from Gate-A approval.")
    if operator != approval.authorized_data_custodian.operator_id:
        raise GateAError("Operator differs from approved Data Custodian.")
    if url is not None:
        approved_url = str(approval.dataset.approved_download_url).rstrip("/")
        if url.rstrip("/") != approved_url:
            raise GateAError("URL differs from Gate-A approval.")
        host = urlparse(url).hostname or ""
        if host not in approval.dataset.approved_hosts:
            raise GateAError("Host differs from Gate-A approval.")
    evidence = approval.rights_evidence
    _check_file(root, evidence.clarification_eml_path, evidence.clarification_eml_sha256)
    _check_file(root, evidence.clarification_pdf_path, evidence.clarification_pdf_sha256)
    _check_file(root, evidence.license_snapshot_path, evidence.license_snapshot_sha256)
    _check_file(root, evidence.project_page_snapshot_path, evidence.project_page_snapshot_sha256)
    _check_file(root, approval.signed_approval_pdf_path, approval.signed_approval_pdf_sha256)
    return approval
