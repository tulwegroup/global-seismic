"""Gate-A evidence bundle generation."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from mvp01.gatea.paths import ensure_gatea_layout, gatea_root_from_env
from mvp01.provenance.checksums import canonical_sha256, sha256_file


def build_evidence_bundle() -> tuple[Path, str]:
    """Build a deterministic evidence bundle excluding the full source archive."""

    root = gatea_root_from_env()
    paths = ensure_gatea_layout(root)
    bundle = paths["evidence"] / "gate_a_evidence_bundle"
    if bundle.exists():
        shutil.rmtree(bundle)
    bundle.mkdir(parents=True)
    included: list[dict[str, str]] = []
    for source_root in (paths["approval"], paths["terms"], paths["reports"], paths["evidence"]):
        for path in sorted(p for p in source_root.rglob("*") if p.is_file()):
            if bundle in path.parents:
                continue
            rel = f"{source_root.name}/{path.relative_to(source_root).as_posix()}"
            target = bundle / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            included.append({"path": rel, "sha256": sha256_file(target)})
    source_refs = [
        {"path": path.name, "sha256": sha256_file(path), "embedded": "false"}
        for path in sorted(paths["source_immutable"].glob("*"))
        if path.is_file()
    ]
    (bundle / "source_archive_references.json").write_text(
        json.dumps(source_refs, indent=2, sort_keys=True), encoding="utf-8"
    )
    manifest_path = bundle / "bundle_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {"included": included, "source_archives": source_refs}, indent=2, sort_keys=True
        ),
        encoding="utf-8",
    )
    checksum, _ = canonical_sha256(bundle)
    (paths["evidence"] / "gate_a_evidence_bundle.sha256").write_text(
        checksum + "\n", encoding="utf-8"
    )
    return bundle, checksum
