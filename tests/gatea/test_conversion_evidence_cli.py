from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml
from typer.testing import CliRunner

from mvp01.cli import app
from mvp01.gatea.cbvs import register_cbvs_inspection
from mvp01.gatea.evidence import build_evidence_bundle
from mvp01.gatea.quarantine import mark_tree_read_only
from mvp01.gatea.reporting import write_closeout_report
from mvp01.gatea.segy import inspect_synthetic_segy, register_segy_export, write_synthetic_segy_npz
from mvp01.gatea.terms import snapshot_terms_from_files
from mvp01.gatea.validation import validate_conversion_exact
from mvp01.gatea.zarr_conversion import convert_synthetic_segy_to_zarr
from tests.gatea.test_approval import make_root


def test_synthetic_segy_zarr_exact_validation(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    root = make_root(tmp_path, monkeypatch)
    data = np.arange(2 * 3 * 4, dtype=np.float32).reshape(2, 3, 4)
    segy = tmp_path / "synthetic_segy.npz"
    write_synthetic_segy_npz(segy, data)
    inspection = inspect_synthetic_segy("segy-audit-v1", segy, root / "reports/segy.json")
    assert inspection.trace_count == 6
    zarr_path = convert_synthetic_segy_to_zarr(
        segy_artifact_id="segy-audit-v1",
        segy_path=segy,
        zarr_artifact_id="zarr-candidate-v1",
        output_root=root / "zarr_candidate",
    )
    report = validate_conversion_exact(segy, zarr_path, root / "reports/conversion.json")
    assert report.exists()


def test_evidence_and_closeout(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    root = make_root(tmp_path, monkeypatch)
    for directory in ("approval", "terms", "reports", "evidence", "source_immutable"):
        (root / directory).mkdir(exist_ok=True)
    (root / "approval/gate_a_approval.yaml").write_text("approval", encoding="utf-8")
    (root / "terms/terms_snapshot.json").write_text("terms", encoding="utf-8")
    (root / "reports/cleanroom_verification.json").write_text("{}", encoding="utf-8")
    (root / "source_immutable/source.tar.gz").write_text("source", encoding="utf-8")
    bundle, checksum = build_evidence_bundle()
    assert bundle.exists()
    assert len(checksum) == 64
    report = write_closeout_report()
    assert "Gate B approved: False" in report.read_text(encoding="utf-8")


def test_gatea_release_to_developers_requires_gate_b(isolated_project) -> None:  # type: ignore[no-untyped-def]
    result = CliRunner().invoke(app, ["gatea", "release-to-developers"])
    assert result.exit_code == 1
    assert "GATE_B_REQUIRED" in result.stderr


def test_terms_cbvs_segy_registration_and_status(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    root = make_root(tmp_path, monkeypatch)
    result = CliRunner().invoke(app, ["gatea", "status"])
    assert result.exit_code == 0, result.stderr
    project = tmp_path / "project.html"
    license_page = tmp_path / "license.html"
    project.write_text("<html>project</html>", encoding="utf-8")
    license_page.write_text("<html>license</html>", encoding="utf-8")
    assert snapshot_terms_from_files(project, license_page).exists()

    cbvs_record = root / "evidence/cbvs_inspection.yaml"
    cbvs_record.write_text(
        yaml.safe_dump(
            {
                "schema_version": "1.0",
                "source_artifact_id": "source-cbvs",
                "inspected_by": "custodian",
                "opendtect_version": "test",
                "reference_volume_name": "1_Original_Seismic.cbvs",
                "notes": "synthetic fixture",
            }
        ),
        encoding="utf-8",
    )
    assert register_cbvs_inspection(cbvs_record).source_artifact_id == "source-cbvs"

    segy_file = tmp_path / "audit.segy"
    segy_file.write_text("synthetic segy placeholder", encoding="utf-8")
    segy_record = root / "evidence/segy_export_record.yaml"
    segy_record.write_text(
        yaml.safe_dump(
            {
                "schema_version": "1.0",
                "source_artifact_id": "source-cbvs",
                "segy_artifact_id": "segy-audit",
                "exported_by": "custodian",
                "opendtect_version": "test",
                "export_settings": {"sample_format": "float32"},
            }
        ),
        encoding="utf-8",
    )
    assert register_segy_export(segy_file, segy_record).segy_artifact_id == "segy-audit"

    locked = tmp_path / "locked"
    locked.mkdir()
    (locked / "file.txt").write_text("x", encoding="utf-8")
    mark_tree_read_only(locked)
    assert locked.exists()
