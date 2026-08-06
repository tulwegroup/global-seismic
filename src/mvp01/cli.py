"""Command-line interface for MVP-01 Phase 0."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from mvp01.baselines.interface import BaselineInterpolator
from mvp01.baselines.linear import LinearInterpolator
from mvp01.baselines.nearest import NearestInterpolator
from mvp01.data.masks import apply_mask, create_mask
from mvp01.data.synthetic import generate_from_config
from mvp01.errors import Mvp01Error, PhaseNotImplementedError
from mvp01.gatea.approval import validate_gatea_approval
from mvp01.gatea.archives import extract_archive_to_quarantine
from mvp01.gatea.cbvs import register_cbvs_inspection
from mvp01.gatea.cleanroom import prepare_clean_candidate, verify_cleanroom
from mvp01.gatea.download import download_approved_source
from mvp01.gatea.evidence import build_evidence_bundle
from mvp01.gatea.manifest import build_manifest, write_manifest
from mvp01.gatea.models import ArchiveLimits
from mvp01.gatea.paths import ensure_gatea_layout, gatea_root_from_env
from mvp01.gatea.reporting import write_closeout_report
from mvp01.gatea.segy import inspect_synthetic_segy, register_segy_export
from mvp01.gatea.terms import snapshot_terms_from_files
from mvp01.gatea.validation import validate_conversion_exact
from mvp01.gatea.zarr_conversion import convert_synthetic_segy_to_zarr
from mvp01.governance.approvals import validate_gate_approval
from mvp01.governance.gates import load_and_validate_project_state
from mvp01.governance.models import Gate, Operation
from mvp01.governance.permissions import GateError, check_permission
from mvp01.metrics.reconstruction import evaluate_artifacts
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event, read_events, verify_ledger
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, get_record, read_records, resolve_artifact

console = Console()
err_console = Console(stderr=True)

app = typer.Typer(no_args_is_help=True)
project_app = typer.Typer(no_args_is_help=True)
artifact_app = typer.Typer(no_args_is_help=True)
synthetic_app = typer.Typer(no_args_is_help=True)
benchmark_app = typer.Typer(no_args_is_help=True)
baseline_app = typer.Typer(no_args_is_help=True)
metrics_app = typer.Typer(no_args_is_help=True)
provenance_app = typer.Typer(no_args_is_help=True)
f3_app = typer.Typer(no_args_is_help=True)
gatea_app = typer.Typer(no_args_is_help=True)
gatea_cleanroom_app = typer.Typer(no_args_is_help=True)
gatea_evidence_app = typer.Typer(no_args_is_help=True)

app.add_typer(project_app, name="project")
app.add_typer(artifact_app, name="artifact")
app.add_typer(synthetic_app, name="synthetic")
app.add_typer(benchmark_app, name="benchmark")
app.add_typer(baseline_app, name="baseline")
app.add_typer(metrics_app, name="metrics")
app.add_typer(provenance_app, name="provenance")
app.add_typer(f3_app, name="f3")
app.add_typer(gatea_app, name="gatea")
gatea_app.add_typer(gatea_cleanroom_app, name="cleanroom")
gatea_app.add_typer(gatea_evidence_app, name="evidence")


def _fail(exc: Exception) -> None:
    err_console.print(str(exc))
    raise typer.Exit(1)


@project_app.command("status")
def project_status() -> None:
    """Show derived gate status."""

    try:
        state = load_and_validate_project_state()
    except Exception as exc:
        _fail(exc)
    console.print(
        json.dumps(
            {
                "project_id": state.project_id,
                "project_version": state.project_version,
                "gate_a_approved": state.gate_a.approved,
                "gate_b_approved": state.gate_b.approved,
            },
            indent=2,
        )
    )


@project_app.command("verify-gates")
def verify_gates() -> None:
    """Verify any approved gates without approving them."""

    try:
        state = load_and_validate_project_state()
        if state.gate_a.approved:
            validate_gate_approval(state, Gate.GATE_A)
        if state.gate_b.approved:
            validate_gate_approval(state, Gate.GATE_B)
    except Exception as exc:
        _fail(exc)
    console.print("Gate state verified.")


@artifact_app.command("register-synthetic")
def register_synthetic(
    path: Annotated[Path, typer.Option(exists=True, file_okay=True, dir_okay=True)],
    metadata: Annotated[Path, typer.Option(exists=True, file_okay=True, dir_okay=False)],
) -> None:
    """Register a synthetic unrestricted artifact from a controlled path."""

    try:
        meta = json.loads(metadata.read_text(encoding="utf-8"))
        artifact_id = str(meta["artifact_id"])
        dataset_id = str(meta["dataset_id"])
        artifact_type = ArtifactType(str(meta.get("artifact_type", "reference_volume")))
        checksum, _ = canonical_sha256(path)
        event = append_event(
            operation="artifact.register-synthetic",
            input_artifact_ids=[],
            output_artifact_ids=[artifact_id],
            config_paths=[],
            artifact_checksums={artifact_id: checksum},
            details={"path": str(path)},
        )
        record = append_record(
            artifact_id=artifact_id,
            dataset_id=dataset_id,
            artifact_type=artifact_type,
            source_type=SourceType.SYNTHETIC,
            control_class=ControlClass.UNRESTRICTED,
            path=path,
            metadata_path=metadata,
            license_policy_id=str(meta.get("license_policy_id", "synthetic-phase0")),
            derivation_category=str(meta.get("derivation_category", "D4")),
            created_by=str(meta.get("created_by", "phase0-cli")),
            provenance_event_id=event.event_id,
        )
    except Exception as exc:
        _fail(exc)
    console.print(record.artifact_id)


@artifact_app.command("list")
def artifact_list() -> None:
    """List registered artifacts."""

    rows = [
        {
            "artifact_id": record.artifact_id,
            "type": record.artifact_type.value,
            "source": record.source_type.value,
            "control": record.control_class.value,
        }
        for record in read_records()
    ]
    console.print(json.dumps(rows, indent=2))


@artifact_app.command("show")
def artifact_show(artifact_id: str) -> None:
    """Show an artifact record."""

    try:
        record = get_record(artifact_id)
    except Exception as exc:
        _fail(exc)
    console.print(record.model_dump_json(indent=2))


@artifact_app.command("verify")
def artifact_verify(artifact_id: str) -> None:
    """Verify artifact policy and checksums."""

    try:
        resolve_artifact(artifact_id)
    except Exception as exc:
        _fail(exc)
    console.print(f"{artifact_id} verified.")


@synthetic_app.command("generate")
def synthetic_generate(config: Annotated[Path, typer.Option(exists=True, dir_okay=False)]) -> None:
    """Generate a deterministic synthetic reference artifact."""

    try:
        artifact_id = generate_from_config(config)
    except Exception as exc:
        _fail(exc)
    console.print(artifact_id)


@benchmark_app.command("create-mask")
def benchmark_create_mask(
    reference_artifact: Annotated[str, typer.Option()],
    config: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Create deterministic gap masks from a registered reference artifact."""

    try:
        artifact_ids = create_mask(reference_artifact, config)
    except Exception as exc:
        _fail(exc)
    console.print(json.dumps(artifact_ids))


@benchmark_app.command("apply-mask")
def benchmark_apply_mask(
    reference_artifact: Annotated[str, typer.Option()],
    mask_artifact: Annotated[str, typer.Option()],
) -> None:
    """Create an observed artifact from registered reference and mask artifacts."""

    try:
        artifact_id = apply_mask(reference_artifact, mask_artifact)
    except Exception as exc:
        _fail(exc)
    console.print(artifact_id)


@baseline_app.command("run")
def baseline_run(
    method: Annotated[str, typer.Option()],
    observed_artifact: Annotated[str, typer.Option()],
    mask_artifact: Annotated[str, typer.Option()],
    uncertainty: Annotated[bool, typer.Option()] = False,
) -> None:
    """Run a registered-artifact baseline."""

    try:
        if method == "linear":
            baseline: BaselineInterpolator = LinearInterpolator(uncertainty=uncertainty)
        elif method == "nearest":
            baseline = NearestInterpolator(uncertainty=uncertainty)
        else:
            raise Mvp01Error(f"Unsupported baseline method: {method}")
        baseline.fit(observed_artifact, mask_artifact)
        result = baseline.predict(observed_artifact, mask_artifact)
    except Exception as exc:
        _fail(exc)
    console.print(result.model_dump_json())


@metrics_app.command("evaluate")
def metrics_evaluate(
    reference_artifact: Annotated[str, typer.Option()],
    prediction_artifact: Annotated[str, typer.Option()],
    mask_artifact: Annotated[str, typer.Option()],
) -> None:
    """Evaluate registered reference, prediction and mask artifacts."""

    try:
        report_id = evaluate_artifacts(reference_artifact, prediction_artifact, mask_artifact)
    except Exception as exc:
        _fail(exc)
    console.print(report_id)


@provenance_app.command("show")
def provenance_show(event_or_artifact_id: str) -> None:
    """Show provenance events by event id or artifact id."""

    matches = [
        event
        for event in read_events()
        if event.event_id == event_or_artifact_id
        or event_or_artifact_id in event.output_artifact_ids
    ]
    if not matches:
        _fail(Mvp01Error(f"No provenance event found for {event_or_artifact_id}"))
    console.print(json.dumps([m.model_dump(mode="json") for m in matches], indent=2, default=str))


@provenance_app.command("verify")
def provenance_verify() -> None:
    """Verify the provenance ledger hash chain."""

    try:
        verify_ledger()
    except Exception as exc:
        _fail(exc)
    console.print("Provenance ledger verified.")


def _f3(operation: Operation) -> None:
    try:
        check_permission(operation, caller=f"cli.{operation.value}")
        raise PhaseNotImplementedError("F3 operations are not implemented in Phase 0.")
    except (GateError, PhaseNotImplementedError) as exc:
        _fail(exc)


@f3_app.command("intake")
def f3_intake() -> None:
    """Blocked F3 intake command."""

    _f3(Operation.DOWNLOAD_F3)


@f3_app.command("inspect")
def f3_inspect() -> None:
    """Blocked F3 inspection command."""

    _f3(Operation.INSPECT_F3)


@f3_app.command("convert")
def f3_convert() -> None:
    """Blocked F3 conversion command."""

    _f3(Operation.CONVERT_F3)


@f3_app.command("partition")
def f3_partition() -> None:
    """Blocked F3 partition command."""

    _f3(Operation.PARTITION_F3)


@f3_app.command("train")
def f3_train() -> None:
    """Blocked F3 training command."""

    _f3(Operation.TRAIN_ON_F3)


@gatea_app.command("status")
def gatea_status() -> None:
    """Show Gate-A tooling status."""

    try:
        root = gatea_root_from_env()
        ensure_gatea_layout(root)
        state = load_and_validate_project_state()
        status = {
            "gatea_root": str(root),
            "gate_a_approved": state.gate_a.approved,
            "gate_b_approved": state.gate_b.approved,
            "mode": "controlled" if state.gate_a.approved else "tooling",
        }
    except Exception as exc:
        _fail(exc)
    console.print(json.dumps(status, indent=2))


@gatea_app.command("verify-approval")
def gatea_verify_approval(
    operation: Annotated[str, typer.Option()] = Operation.DOWNLOAD_F3.value,
) -> None:
    """Validate the external Gate-A approval record."""

    try:
        root = gatea_root_from_env()
        approval = validate_gatea_approval(root=root, operation=Operation(operation))
    except Exception as exc:
        _fail(exc)
    console.print(approval.approval_id)


@gatea_app.command("download")
def gatea_download() -> None:
    """Download the exact approved source package."""

    try:
        path = download_approved_source()
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@gatea_app.command("snapshot-terms")
def gatea_snapshot_terms(
    project_page: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    license_page: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Register custodian-supplied terms snapshots."""

    try:
        path = snapshot_terms_from_files(project_page, license_page)
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@gatea_app.command("manifest-source")
def gatea_manifest_source(
    package_dir: Annotated[Path, typer.Option(exists=True, file_okay=False)],
) -> None:
    """Generate a deterministic source-package manifest."""

    try:
        root = gatea_root_from_env()
        paths = ensure_gatea_layout(root)
        entries = build_manifest(package_dir)
        json_path, _tsv_path = write_manifest(entries, paths["evidence"])
    except Exception as exc:
        _fail(exc)
    console.print(str(json_path))


@gatea_app.command("extract-quarantine")
def gatea_extract_quarantine(
    archive: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Safely extract a source archive into quarantine."""

    try:
        root = gatea_root_from_env()
        paths = ensure_gatea_layout(root)
        output = extract_archive_to_quarantine(archive, paths["quarantine"], ArchiveLimits())
    except Exception as exc:
        _fail(exc)
    console.print(str(output))


@gatea_app.command("classify")
def gatea_classify(
    classification_file: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    manifest: Annotated[Path, typer.Option(exists=True, dir_okay=False)] = Path(
        "source_package_manifest.json"
    ),
) -> None:
    """Validate final custodian classification coverage."""

    try:
        from mvp01.gatea.cleanroom import load_manifest, validate_classification_file

        result = validate_classification_file(load_manifest(manifest), classification_file)
    except Exception as exc:
        _fail(exc)
    console.print(json.dumps(result, indent=2, sort_keys=True))


@gatea_app.command("prepare-clean-candidate")
def gatea_prepare_clean_candidate(
    quarantine_dir: Annotated[Path, typer.Option(exists=True, file_okay=False)],
    manifest: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    classification_file: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Prepare a Gate-B-controlled clean candidate."""

    try:
        path = prepare_clean_candidate(
            quarantine_dir=quarantine_dir,
            manifest_path=manifest,
            classification_file=classification_file,
        )
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@gatea_cleanroom_app.command("verify")
def gatea_cleanroom_verify() -> None:
    """Verify Gate-A clean-room controls."""

    try:
        path = verify_cleanroom()
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@gatea_app.command("register-cbvs-inspection")
def gatea_register_cbvs_inspection(
    record: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Register a custodian CBVS inspection record."""

    try:
        output = register_cbvs_inspection(record)
    except Exception as exc:
        _fail(exc)
    console.print(output.model_dump_json())


@gatea_app.command("register-segy-export")
def gatea_register_segy_export(
    segy_file: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    record: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
) -> None:
    """Register a custodian SEG-Y export record."""

    try:
        output = register_segy_export(segy_file, record)
    except Exception as exc:
        _fail(exc)
    console.print(output.model_dump_json())


@gatea_app.command("inspect-segy")
def gatea_inspect_segy(
    artifact_id: Annotated[str, typer.Option()],
    segy_file: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    report: Annotated[Path, typer.Option()],
) -> None:
    """Inspect synthetic SEG-Y audit geometry."""

    try:
        inspection = inspect_synthetic_segy(artifact_id, segy_file, report)
    except Exception as exc:
        _fail(exc)
    console.print(inspection.model_dump_json())


@gatea_app.command("convert-zarr")
def gatea_convert_zarr(
    segy_artifact: Annotated[str, typer.Option()],
    segy_file: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    zarr_artifact: Annotated[str, typer.Option()],
) -> None:
    """Convert a synthetic SEG-Y audit artifact to Zarr."""

    try:
        root = gatea_root_from_env()
        paths = ensure_gatea_layout(root)
        path = convert_synthetic_segy_to_zarr(
            segy_artifact_id=segy_artifact,
            segy_path=segy_file,
            zarr_artifact_id=zarr_artifact,
            output_root=paths["zarr_candidate"],
        )
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@gatea_app.command("validate-conversion")
def gatea_validate_conversion(
    segy_file: Annotated[Path, typer.Option(exists=True, dir_okay=False)],
    zarr_path: Annotated[Path, typer.Option(exists=True, file_okay=False)],
) -> None:
    """Validate exact SEG-Y-to-Zarr conversion."""

    try:
        root = gatea_root_from_env()
        paths = ensure_gatea_layout(root)
        report = validate_conversion_exact(
            segy_file,
            zarr_path,
            paths["reports"] / "conversion_integrity_report.json",
        )
    except Exception as exc:
        _fail(exc)
    console.print(str(report))


@gatea_evidence_app.command("build")
def gatea_evidence_build() -> None:
    """Build the Gate-A evidence bundle."""

    try:
        bundle, checksum = build_evidence_bundle()
    except Exception as exc:
        _fail(exc)
    console.print(json.dumps({"bundle": str(bundle), "sha256": checksum}, indent=2))


@gatea_app.command("closeout-report")
def gatea_closeout_report() -> None:
    """Generate the Gate-A close-out report."""

    try:
        path = write_closeout_report()
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@gatea_app.command("release-to-developers")
def gatea_release_to_developers() -> None:
    """Gate A cannot release controlled data to developers."""

    _f3(Operation.PUBLISH_F3_DERIVATIVES)
