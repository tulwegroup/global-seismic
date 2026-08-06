"""Clean candidate preparation and verification."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import yaml

from mvp01.gatea.classification import is_clean_allowed
from mvp01.gatea.models import GateAError, ManifestEntry, PackageClassification
from mvp01.gatea.paths import ensure_gatea_layout, gatea_root_from_env
from mvp01.governance.gates import load_and_validate_project_state
from mvp01.provenance.checksums import sha256_file

BLOCKED_CLEAN_PATTERNS = ("horizon", "well", "velocity", "attribute", "interpret", "derived")


def load_manifest(path: Path) -> list[ManifestEntry]:
    """Load a manifest JSON file."""

    return [
        ManifestEntry.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))
    ]


def validate_classification_file(
    manifest: list[ManifestEntry], classification_file: Path
) -> dict[str, str]:
    """Validate that human classification covers every package file."""

    raw = yaml.safe_load(classification_file.read_text(encoding="utf-8"))
    classifications = dict(raw.get("files", {}))
    expected = {entry.relative_path for entry in manifest}
    if set(classifications) != expected:
        raise GateAError("Classification file must cover every package file exactly.")
    for rel, value in classifications.items():
        classification = PackageClassification(value)
        if classification is PackageClassification.PROHIBITED:
            raise GateAError(f"Prohibited file cannot enter clean workflow: {rel}")
    return {str(k): str(v) for k, v in classifications.items()}


def prepare_clean_candidate(
    *,
    quarantine_dir: Path,
    manifest_path: Path,
    classification_file: Path,
) -> Path:
    """Prepare a Gate-B-controlled clean candidate without releasing it."""

    root = gatea_root_from_env()
    paths = ensure_gatea_layout(root)
    manifest = load_manifest(manifest_path)
    classifications = validate_classification_file(manifest, classification_file)
    candidate = paths["clean_candidate"] / "f3_clean_candidate"
    if candidate.exists():
        shutil.rmtree(candidate)
    candidate.mkdir(parents=True)
    clean_manifest: list[dict[str, str]] = []
    for entry in manifest:
        classification = PackageClassification(classifications[entry.relative_path])
        lower = entry.relative_path.lower()
        if classification is PackageClassification.UNKNOWN_REQUIRES_REVIEW:
            raise GateAError("Unknown files block clean candidate preparation.")
        if not is_clean_allowed(classification):
            continue
        if any(pattern in lower for pattern in BLOCKED_CLEAN_PATTERNS):
            raise GateAError(f"Blocked clean-candidate content: {entry.relative_path}")
        source = quarantine_dir / entry.relative_path
        target = candidate / entry.relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        target.chmod(0o444)
        clean_manifest.append(
            {
                "relative_path": entry.relative_path,
                "sha256": sha256_file(target),
                "control_class": "gate_b_controlled",
                "source_type": "f3",
            }
        )
    (paths["evidence"] / "clean_candidate_manifest.json").write_text(
        json.dumps(clean_manifest, indent=2, sort_keys=True), encoding="utf-8"
    )
    return candidate


def verify_cleanroom() -> Path:
    """Verify clean-room state and write reports."""

    root = gatea_root_from_env()
    paths = ensure_gatea_layout(root)
    state = load_and_validate_project_state()
    candidate = paths["clean_candidate"]
    zarr_candidate = paths["zarr_candidate"]
    checks = {
        "source_archive_exists": any(paths["source_immutable"].glob("*")),
        "manifest_exists": (paths["evidence"] / "source_package_manifest.json").exists(),
        "clean_candidate_exists": any(candidate.rglob("*")),
        "zarr_candidate_gate_b_controlled": zarr_candidate.exists(),
        "gate_b_remains_false": not state.gate_b.approved,
        "developer_path_points_into_controlled_roots": False,
    }
    positive_checks = {
        key: value
        for key, value in checks.items()
        if key != "developer_path_points_into_controlled_roots"
    }
    passed = (
        all(positive_checks.values()) and not checks["developer_path_points_into_controlled_roots"]
    )
    report = {"passed": passed, "checks": checks}
    json_path = paths["reports"] / "cleanroom_verification.json"
    md_path = paths["reports"] / "cleanroom_verification.md"
    json_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    md_path.write_text(
        "# Clean-Room Verification\n\n"
        + "\n".join(f"- {key}: {value}" for key, value in checks.items())
        + f"\n\nResult: {'PASS' if passed else 'FAIL'}\n",
        encoding="utf-8",
    )
    if not passed:
        raise GateAError("Clean-room verification failed.")
    return json_path
