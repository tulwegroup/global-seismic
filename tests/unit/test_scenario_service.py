from __future__ import annotations

from pathlib import Path

from mvp01.registry.models import ArtifactType, ControlClass, SourceType
from mvp01.registry.store import get_record, read_records
from mvp01.scenario.query import QueryIntent, QueryRequest, QueryResult
from mvp01.scenario.registry import list_scenarios
from mvp01.scenario.service import (
    scenario_compare_response,
    scenario_explain_response,
    scenario_generate_response,
    scenario_show_response,
    validate_scenario_config,
)


def test_scenario_registry_and_contracts_validate(isolated_project) -> None:  # type: ignore[no-untyped-def]
    scenarios = list_scenarios()
    assert {scenario.scenario_id for scenario in scenarios} == {
        "synthetic-r1",
        "synthetic-r2",
        "synthetic-pm1",
        "synthetic-ft1",
        "synthetic-s1",
        "synthetic-c1",
    }
    for scenario in scenarios:
        parsed = validate_scenario_config(scenario.config_path)
        assert parsed.aoi is not None
        assert parsed.aoi.coordinate_reference == "LOCAL_SYNTHETIC_CARTESIAN"
        assert parsed.scenario_id == scenario.scenario_id


def test_scenario_show_explain_compare_are_chat_ready(
    isolated_project,
) -> None:  # type: ignore[no-untyped-def]
    shown = scenario_show_response("synthetic-s1")
    assert shown["scenario_id"] == "synthetic-s1"
    assert shown["difficulty"] == "moderate"
    explained = scenario_explain_response("synthetic-s1")
    assert "synthetic-only" in str(explained["summary"])
    compared = scenario_compare_response("synthetic-r1", "synthetic-s1")
    assert compared["differences"]


def test_scenario_generate_registers_reference_and_truth_masks(
    isolated_project,
) -> None:  # type: ignore[no-untyped-def]
    response = scenario_generate_response("synthetic-s1")
    artifact_ids = response["generated_artifact_ids"]
    assert "synthetic-aoi-reference-v1" in artifact_ids
    truth_ids = [
        artifact_id for artifact_id in artifact_ids if str(artifact_id).endswith("truth-v1")
    ]
    assert {
        "synthetic-aoi-reference-v1-fault-truth-v1",
        "synthetic-aoi-reference-v1-salt-truth-v1",
    }.issubset(set(truth_ids))
    reference = get_record("synthetic-aoi-reference-v1")
    assert reference.artifact_type is ArtifactType.REFERENCE_VOLUME
    for truth_id in truth_ids:
        record = get_record(str(truth_id))
        assert record.artifact_type is ArtifactType.TRUTH_MASK
        assert record.source_type is SourceType.SYNTHETIC
        assert record.control_class is ControlClass.UNRESTRICTED
        assert Path(record.path).exists()
    assert len(read_records()) >= 5


def test_chat_ready_query_contracts() -> None:
    request = QueryRequest(intent=QueryIntent.DESCRIBE_SCENARIO, scenario_id="synthetic-s1")
    assert request.intent is QueryIntent.DESCRIBE_SCENARIO
    result = QueryResult(
        intent=QueryIntent.DESCRIBE_SCENARIO,
        status="ok",
        machine_result={"scenario_id": "synthetic-s1"},
        human_explanation="Synthetic scenario described.",
    )
    assert result.machine_result["scenario_id"] == "synthetic-s1"
