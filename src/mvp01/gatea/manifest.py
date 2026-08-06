"""Gate-A package manifests."""

from __future__ import annotations

import json
import mimetypes
from pathlib import Path

from mvp01.gatea.classification import classify_package_path
from mvp01.gatea.models import ManifestEntry
from mvp01.provenance.checksums import sha256_file


def build_manifest(root: Path) -> list[ManifestEntry]:
    """Build a deterministic manifest for a package directory."""

    entries: list[ManifestEntry] = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        classification, reason = classify_package_path(rel)
        stat = path.stat()
        entries.append(
            ManifestEntry(
                relative_path=rel,
                normalized_path=rel,
                size=stat.st_size,
                sha256=sha256_file(path),
                mime_guess=mimetypes.guess_type(path.name)[0],
                extension=path.suffix.lower(),
                file_type="regular_file",
                permission_bits=oct(stat.st_mode & 0o777),
                modified_time=None,
                package_classification=classification,
                classification_reason=reason,
                human_review_status="pending"
                if classification.value.startswith("unknown")
                else "automatic",
                control_class="quarantined",
                approved_purpose=None,
            )
        )
    return entries


def write_manifest(entries: list[ManifestEntry], evidence_root: Path) -> tuple[Path, Path]:
    """Write JSON and TSV manifests and return their paths."""

    evidence_root.mkdir(parents=True, exist_ok=True)
    json_path = evidence_root / "source_package_manifest.json"
    tsv_path = evidence_root / "source_package_manifest.tsv"
    json_path.write_text(
        json.dumps([entry.model_dump(mode="json") for entry in entries], indent=2, sort_keys=True),
        encoding="utf-8",
    )
    headers = list(ManifestEntry.model_fields)
    rows = ["\t".join(headers)]
    for entry in entries:
        data = entry.model_dump(mode="json")
        rows.append("\t".join("" if data[name] is None else str(data[name]) for name in headers))
    tsv_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return json_path, tsv_path
