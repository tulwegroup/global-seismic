from __future__ import annotations

import json
from pathlib import Path

import pytest

from mvp01.errors import ArtifactError
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event, verify_ledger
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, resolve_artifact


def test_file_checksum_and_registry_verification(isolated_project) -> None:  # type: ignore[no-untyped-def]
    path = Path("data/synthetic/a.txt")
    meta = Path("data/synthetic/a.metadata.json")
    path.write_text("abc", encoding="utf-8")
    meta.write_text(json.dumps({"artifact_id": "a", "dataset_id": "d"}), encoding="utf-8")
    checksum, manifest = canonical_sha256(path)
    assert checksum == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert manifest is None
    event = append_event(
        operation="test",
        input_artifact_ids=[],
        output_artifact_ids=["a"],
        config_paths=[],
        artifact_checksums={"a": checksum},
    )
    append_record(
        artifact_id="a",
        dataset_id="d",
        artifact_type=ArtifactType.REPORT,
        source_type=SourceType.SYNTHETIC,
        control_class=ControlClass.UNRESTRICTED,
        path=path,
        metadata_path=meta,
        license_policy_id="synthetic",
        derivation_category="D4",
        created_by="test",
        provenance_event_id=event.event_id,
    )
    assert resolve_artifact("a").artifact_id == "a"
    path.write_text("changed", encoding="utf-8")
    with pytest.raises(ArtifactError, match="Checksum"):
        resolve_artifact("a")


def test_provenance_hash_chain_detects_edit(isolated_project) -> None:  # type: ignore[no-untyped-def]
    append_event(
        operation="one",
        input_artifact_ids=[],
        output_artifact_ids=["one"],
        config_paths=[],
        artifact_checksums={},
    )
    append_event(
        operation="two",
        input_artifact_ids=["one"],
        output_artifact_ids=["two"],
        config_paths=[],
        artifact_checksums={},
    )
    verify_ledger()
    ledger = Path("data/provenance/events.jsonl")
    ledger.write_text(
        ledger.read_text(encoding="utf-8").replace("one", "edited", 1), encoding="utf-8"
    )
    with pytest.raises(Exception, match="hash"):
        verify_ledger()
