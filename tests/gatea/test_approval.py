from __future__ import annotations

import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml

from mvp01.gatea.approval import validate_gatea_approval
from mvp01.gatea.models import GateAError
from mvp01.gatea.paths import ensure_gatea_layout
from mvp01.governance.models import Operation
from mvp01.provenance.checksums import sha256_file


def make_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path.parent / f"gatea-root-{tmp_path.name}"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(mode=0o700)
    monkeypatch.setenv("GATEA_ROOT", str(root))
    ensure_gatea_layout(root)
    return root


def write_valid_approval(root: Path, *, operator: str = "custodian") -> Path:
    files = {
        "approval/clarification.eml": "email",
        "approval/clarification.pdf": "pdf",
        "terms/license.html": "license",
        "terms/project.html": "project",
        "approval/signed.pdf": "signed",
    }
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    approval = {
        "schema_version": "1.0",
        "approval_id": "gate-a-test-001",
        "project_id": "mvp-01",
        "gate": "gate_a",
        "approved": True,
        "effective_at": (datetime.now(UTC) - timedelta(hours=1)).isoformat(),
        "expires_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
        "authorized_data_custodian": {
            "name": "Custodian",
            "operator_id": operator,
            "organization": "Test",
        },
        "authorized_operations": ["download_f3", "inspect_f3", "convert_f3"],
        "prohibited_operations": [
            "train_on_f3",
            "fit_baselines_on_f3",
            "partition_f3",
            "preprocess_f3",
            "publish_f3_derivatives",
            "release_f3_to_developers",
        ],
        "dataset": {
            "dataset_id": "f3-demo-2023",
            "project_name": "F3 Demo 2023",
            "source_type": "f3",
            "approved_project_page_url": "https://approved.example/project",
            "approved_download_url": "https://approved.example/f3.tar.gz",
            "approved_hosts": ["approved.example"],
            "approved_redirect_hosts": ["redirect.example"],
            "expected_license": "CC BY-SA 3.0",
            "expected_archive_format": "tar.gz",
            "expected_size_bytes": {"minimum": 1, "maximum": 1000000},
        },
        "rights_evidence": {
            "clarification_eml_path": "approval/clarification.eml",
            "clarification_eml_sha256": sha256_file(root / "approval/clarification.eml"),
            "clarification_pdf_path": "approval/clarification.pdf",
            "clarification_pdf_sha256": sha256_file(root / "approval/clarification.pdf"),
            "license_snapshot_path": "terms/license.html",
            "license_snapshot_sha256": sha256_file(root / "terms/license.html"),
            "project_page_snapshot_path": "terms/project.html",
            "project_page_snapshot_sha256": sha256_file(root / "terms/project.html"),
        },
        "signatories": {
            "rights_reviewer": {"name": "Legal", "role": "Legal/Rights Reviewer"},
            "project_lead": {"name": "Lead", "role": "Project Lead"},
            "data_custodian": {"name": "Custodian", "role": "Data Custodian"},
        },
        "signed_approval_pdf_path": "approval/signed.pdf",
        "signed_approval_pdf_sha256": sha256_file(root / "approval/signed.pdf"),
    }
    path = root / "approval/gate_a_approval.yaml"
    path.write_text(yaml.safe_dump(approval), encoding="utf-8")
    return path


def test_valid_approval_and_fail_closed_cases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_root(tmp_path, monkeypatch)
    write_valid_approval(root)
    monkeypatch.setenv("MVP01_OPERATOR_ID", "custodian")
    approval = validate_gatea_approval(root=root, operation=Operation.DOWNLOAD_F3)
    assert approval.approval_id == "gate-a-test-001"
    with pytest.raises(GateAError, match="not authorized"):
        validate_gatea_approval(root=root, operation=Operation.TRAIN_ON_F3)
    monkeypatch.setenv("MVP01_OPERATOR_ID", "developer")
    with pytest.raises(GateAError, match="Operator"):
        validate_gatea_approval(root=root, operation=Operation.DOWNLOAD_F3)
    monkeypatch.setenv("MVP01_OPERATOR_ID", "custodian")
    (root / "terms/license.html").write_text("changed", encoding="utf-8")
    with pytest.raises(GateAError, match="checksum"):
        validate_gatea_approval(root=root, operation=Operation.DOWNLOAD_F3)


def test_missing_approval_blocks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = make_root(tmp_path, monkeypatch)
    with pytest.raises(GateAError, match="GATE_A_NOT_APPROVED"):
        validate_gatea_approval(root=root, operation=Operation.DOWNLOAD_F3)
