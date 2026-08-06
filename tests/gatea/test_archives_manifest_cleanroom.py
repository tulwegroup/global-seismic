from __future__ import annotations

import tarfile
import zipfile
from pathlib import Path

import pytest
import yaml

from mvp01.gatea.archives import extract_archive_to_quarantine
from mvp01.gatea.cleanroom import (
    prepare_clean_candidate,
    validate_classification_file,
    verify_cleanroom,
)
from mvp01.gatea.manifest import build_manifest, write_manifest
from mvp01.gatea.models import ArchiveLimits, GateAError
from tests.gatea.test_approval import make_root


def _tar(path: Path, files: dict[str, str]) -> Path:
    work = path.parent / "work"
    work.mkdir()
    for rel, text in files.items():
        target = work / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    with tarfile.open(path, "w:gz") as archive:
        for file in sorted(work.rglob("*")):
            if file.is_file():
                archive.add(file, arcname=file.relative_to(work).as_posix())
    return path


def test_safe_archive_manifest_and_clean_candidate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_root(tmp_path, monkeypatch)
    archive = _tar(
        tmp_path / "package.tar.gz",
        {"1_Original_Seismic.cbvs": "cbvs", "geometry.txt": "geometry", "horizon.txt": "derived"},
    )
    extracted = extract_archive_to_quarantine(archive, root / "quarantine", ArchiveLimits())
    entries = build_manifest(extracted)
    assert [entry.relative_path for entry in entries] == [
        "1_Original_Seismic.cbvs",
        "geometry.txt",
        "horizon.txt",
    ]
    manifest_json, _manifest_tsv = write_manifest(entries, root / "evidence")
    classification = {
        "files": {
            "1_Original_Seismic.cbvs": "reference_candidate",
            "geometry.txt": "required_geometry",
            "horizon.txt": "quarantined_interpretation",
        }
    }
    classification_file = root / "approval/package_classification.yaml"
    classification_file.write_text(yaml.safe_dump(classification), encoding="utf-8")
    validate_classification_file(entries, classification_file)
    candidate = prepare_clean_candidate(
        quarantine_dir=extracted,
        manifest_path=manifest_json,
        classification_file=classification_file,
    )
    assert (candidate / "1_Original_Seismic.cbvs").exists()
    assert (candidate / "geometry.txt").exists()
    assert not (candidate / "horizon.txt").exists()


def test_unsafe_archive_rejected(tmp_path: Path) -> None:
    archive_path = tmp_path / "bad.tar"
    payload = tmp_path / "payload.txt"
    payload.write_text("bad", encoding="utf-8")
    with tarfile.open(archive_path, "w") as archive:
        archive.add(payload, arcname="../escape.txt")
    with pytest.raises(GateAError, match="traversal"):
        extract_archive_to_quarantine(archive_path, tmp_path / "quarantine", ArchiveLimits())


def test_unknown_classification_blocks_clean_candidate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_root(tmp_path, monkeypatch)
    archive = _tar(tmp_path / "package.tar.gz", {"mystery.bin": "?"})
    extracted = extract_archive_to_quarantine(archive, root / "quarantine", ArchiveLimits())
    entries = build_manifest(extracted)
    manifest_json, _ = write_manifest(entries, root / "evidence")
    classification_file = root / "approval/package_classification.yaml"
    classification_file.write_text(
        yaml.safe_dump({"files": {"mystery.bin": "unknown_requires_review"}}),
        encoding="utf-8",
    )
    with pytest.raises(GateAError, match="Unknown"):
        prepare_clean_candidate(
            quarantine_dir=extracted,
            manifest_path=manifest_json,
            classification_file=classification_file,
        )


def test_zip_extraction_and_cleanroom_verify(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_root(tmp_path, monkeypatch)
    archive = tmp_path / "package.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("1_Original_Seismic.cbvs", "cbvs")
        handle.writestr("geometry.txt", "geometry")
    extracted = extract_archive_to_quarantine(archive, root / "quarantine", ArchiveLimits())
    entries = build_manifest(extracted)
    manifest_json, _ = write_manifest(entries, root / "evidence")
    classification_file = root / "approval/package_classification.yaml"
    classification_file.write_text(
        yaml.safe_dump(
            {
                "files": {
                    "1_Original_Seismic.cbvs": "reference_candidate",
                    "geometry.txt": "required_geometry",
                }
            }
        ),
        encoding="utf-8",
    )
    prepare_clean_candidate(
        quarantine_dir=extracted,
        manifest_path=manifest_json,
        classification_file=classification_file,
    )
    (root / "source_immutable/source.zip").write_text("source", encoding="utf-8")
    (root / "zarr_candidate/candidate.zarr").mkdir()
    report = verify_cleanroom()
    assert report.exists()
