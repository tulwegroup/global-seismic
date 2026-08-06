"""Terms and rights snapshot tooling."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from mvp01.gatea.paths import ensure_gatea_layout, gatea_root_from_env
from mvp01.provenance.checksums import sha256_file
from mvp01.provenance.ledger import append_event


def snapshot_terms_from_files(project_page: Path, license_page: Path) -> Path:
    """Register custodian-supplied terms snapshots without interpreting them."""

    root = gatea_root_from_env()
    paths = ensure_gatea_layout(root)
    output = paths["terms"] / "terms_snapshot.json"
    record = {
        "captured_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "project_page_path": str(project_page),
        "project_page_sha256": sha256_file(project_page),
        "license_page_path": str(license_page),
        "license_page_sha256": sha256_file(license_page),
        "legal_interpretation": None,
    }
    output.write_text(json.dumps(record, indent=2, sort_keys=True), encoding="utf-8")
    append_event(
        operation="gatea.snapshot-terms",
        input_artifact_ids=[],
        output_artifact_ids=["terms_snapshot"],
        config_paths=[],
        artifact_checksums={"terms_snapshot": sha256_file(output)},
        details=record,
    )
    return output
