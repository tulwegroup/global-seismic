from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from mvp01.aurora.commands import execute_query
from mvp01.cli import app
from mvp01.registry.models import ArtifactType
from mvp01.registry.store import get_record
from mvp01.scenario.query import QueryIntent, QueryRequest


def test_aurora_structured_synthetic_workflow(isolated_project) -> None:  # type: ignore[no-untyped-def]
    listed = execute_query(QueryRequest(intent=QueryIntent.LIST_SCENARIOS))
    assert listed.status == "success"
    assert listed.machine_result["scenarios"]

    generated = execute_query(
        QueryRequest(intent=QueryIntent.GENERATE_SCENARIO, scenario_id="synthetic-s1")
    )
    assert generated.status == "success"
    artifact_ids = generated.machine_result["generated_artifact_ids"]
    assert "synthetic-aoi-reference-v1-salt-truth-v1" in artifact_ids

    gap = execute_query(
        QueryRequest(
            intent=QueryIntent.CREATE_GAP,
            reference_artifact_id="synthetic-aoi-reference-v1",
            gap_width=8,
            gap_count=1,
            seed=1234,
        )
    )
    assert gap.status == "success"
    mask_id = str(gap.machine_result["mask_artifact_ids"][0])  # type: ignore[index]
    observed_id = str(gap.machine_result["observed_artifact_id"])

    linear = execute_query(
        QueryRequest(
            intent=QueryIntent.RUN_BASELINE,
            method="linear",
            observed_artifact_id=observed_id,
            mask_artifact_id=mask_id,
        )
    )
    nearest = execute_query(
        QueryRequest(
            intent=QueryIntent.RUN_BASELINE,
            method="nearest",
            observed_artifact_id=observed_id,
            mask_artifact_id=mask_id,
        )
    )
    assert linear.status == nearest.status == "success"

    compared = execute_query(
        QueryRequest(
            intent=QueryIntent.COMPARE_RECONSTRUCTIONS,
            reference_artifact_id="synthetic-aoi-reference-v1",
            mask_artifact_id=mask_id,
            left_prediction_artifact_id=str(linear.machine_result["prediction_artifact_id"]),
            right_prediction_artifact_id=str(nearest.machine_result["prediction_artifact_id"]),
        )
    )
    assert compared.status == "success"
    assert "winner_by_masked_rmse" in compared.machine_result
    assert "not field validation" in compared.human_explanation

    rendered = execute_query(
        QueryRequest(
            intent=QueryIntent.RENDER_ARTIFACT,
            reference_artifact_id="synthetic-aoi-reference-v1",
            overlay_artifact_id="synthetic-aoi-reference-v1-fault-truth-v1",
        )
    )
    assert rendered.status == "success"
    render_record = get_record(str(rendered.machine_result["render_artifact_id"]))
    assert render_record.artifact_type is ArtifactType.RENDERED_IMAGE
    assert Path(render_record.path).exists()

    provenance = execute_query(QueryRequest(intent=QueryIntent.VERIFY_PROVENANCE))
    assert provenance.status == "success"


def test_aurora_refuses_controlled_f3_plainly(isolated_project) -> None:  # type: ignore[no-untyped-def]
    result = execute_query(
        QueryRequest(intent=QueryIntent.EXPLAIN_REFUSAL, operation="download_f3")
    )
    assert result.status == "refused"
    assert "Request refused" in result.human_explanation
    assert "required approval is not currently valid" in result.human_explanation


def test_cli_aurora_run_request_file(isolated_project) -> None:  # type: ignore[no-untyped-def]
    request_path = Path("data/temporary/list-scenarios-request.json")
    request_path.write_text('{"intent": "list_scenarios"}', encoding="utf-8")
    result = CliRunner().invoke(app, ["aurora", "run", "--request", str(request_path)])
    assert result.exit_code == 0, result.stderr
    assert "human_explanation" in result.stdout
    assert "machine_result" in result.stdout
