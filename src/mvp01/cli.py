"""Command-line interface for MVP-01 Phase 0."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from mvp01.aurora.commands import execute_query
from mvp01.aurora.server import serve_chat
from mvp01.baselines.interface import BaselineInterpolator
from mvp01.baselines.linear import LinearInterpolator
from mvp01.baselines.nearest import NearestInterpolator
from mvp01.data.masks import apply_mask, create_mask
from mvp01.data.synthetic import generate_from_config
from mvp01.errors import Mvp01Error, PhaseNotImplementedError
from mvp01.governance.approvals import validate_gate_approval
from mvp01.governance.gates import load_and_validate_project_state
from mvp01.governance.models import Gate, Operation
from mvp01.governance.permissions import GateError, check_permission
from mvp01.metrics.reconstruction import evaluate_artifacts
from mvp01.provenance.checksums import canonical_sha256
from mvp01.provenance.ledger import append_event, read_events, verify_ledger
from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import append_record, get_record, read_records, resolve_artifact
from mvp01.scenario.query import QueryRequest
from mvp01.scenario.render import render_slice
from mvp01.scenario.service import (
    scenario_compare_response,
    scenario_explain_response,
    scenario_generate_response,
    scenario_list_response,
    scenario_show_response,
    to_pretty_json,
    validate_scenario_config,
)

console = Console()
err_console = Console(stderr=True)

app = typer.Typer(no_args_is_help=True)
project_app = typer.Typer(no_args_is_help=True)
artifact_app = typer.Typer(no_args_is_help=True)
synthetic_app = typer.Typer(no_args_is_help=True)
scenario_app = typer.Typer(no_args_is_help=True)
aurora_app = typer.Typer(no_args_is_help=True)
benchmark_app = typer.Typer(no_args_is_help=True)
baseline_app = typer.Typer(no_args_is_help=True)
metrics_app = typer.Typer(no_args_is_help=True)
provenance_app = typer.Typer(no_args_is_help=True)
f3_app = typer.Typer(no_args_is_help=True)

app.add_typer(project_app, name="project")
app.add_typer(artifact_app, name="artifact")
app.add_typer(synthetic_app, name="synthetic")
app.add_typer(scenario_app, name="scenario")
app.add_typer(aurora_app, name="aurora")
app.add_typer(benchmark_app, name="benchmark")
app.add_typer(baseline_app, name="baseline")
app.add_typer(metrics_app, name="metrics")
app.add_typer(provenance_app, name="provenance")
app.add_typer(f3_app, name="f3")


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


@scenario_app.command("list")
def scenario_list() -> None:
    """List registered synthetic AOI scenarios."""

    try:
        response = scenario_list_response()
    except Exception as exc:
        _fail(exc)
    console.print(to_pretty_json(response))


@scenario_app.command("show")
def scenario_show(scenario_id: str) -> None:
    """Show a registered synthetic AOI scenario."""

    try:
        response = scenario_show_response(scenario_id)
    except Exception as exc:
        _fail(exc)
    console.print(to_pretty_json(response))


@scenario_app.command("explain")
def scenario_explain(scenario_id: str) -> None:
    """Explain a synthetic AOI scenario in chat-ready language."""

    try:
        response = scenario_explain_response(scenario_id)
    except Exception as exc:
        _fail(exc)
    console.print(to_pretty_json(response))


@scenario_app.command("validate")
def scenario_validate(config: Annotated[Path, typer.Option(exists=True, dir_okay=False)]) -> None:
    """Validate a synthetic AOI scenario contract."""

    try:
        parsed = validate_scenario_config(config)
    except Exception as exc:
        _fail(exc)
    console.print(parsed.model_dump_json(indent=2))


@scenario_app.command("generate")
def scenario_generate(scenario_id: str) -> None:
    """Generate a registered scenario and its truth masks."""

    try:
        response = scenario_generate_response(scenario_id)
    except Exception as exc:
        _fail(exc)
    console.print(to_pretty_json(response))


@scenario_app.command("compare")
def scenario_compare(left_id: str, right_id: str) -> None:
    """Compare two registered synthetic AOI scenarios."""

    try:
        response = scenario_compare_response(left_id, right_id)
    except Exception as exc:
        _fail(exc)
    console.print(to_pretty_json(response))


@scenario_app.command("render")
def scenario_render(
    artifact_id: Annotated[str, typer.Argument()],
    axis: Annotated[str, typer.Option()] = "inline",
    index: Annotated[int | None, typer.Option()] = None,
    overlay_artifact: Annotated[str | None, typer.Option()] = None,
) -> None:
    """Render a diagnostic PNG slice with an optional truth-mask overlay."""

    try:
        path = render_slice(
            artifact_id,
            axis=axis,
            index=index,
            overlay_artifact_id=overlay_artifact,
        )
    except Exception as exc:
        _fail(exc)
    console.print(str(path))


@aurora_app.command("run")
def aurora_run(request: Annotated[Path, typer.Option(exists=True, dir_okay=False)]) -> None:
    """Run a structured Aurora QueryRequest JSON file."""

    try:
        parsed = QueryRequest.model_validate_json(request.read_text(encoding="utf-8"))
        result = execute_query(parsed)
    except Exception as exc:
        _fail(exc)
    console.print(result.model_dump_json(indent=2))


@aurora_app.command("chat")
def aurora_chat(
    host: Annotated[str, typer.Option()] = "127.0.0.1",
    port: Annotated[int, typer.Option()] = 8765,
) -> None:
    """Start the local Aurora chat shell."""

    console.print(f"Aurora chat shell listening at http://{host}:{port}")
    serve_chat(host, port)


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
