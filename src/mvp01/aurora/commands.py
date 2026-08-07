"""Deterministic Aurora command orchestration over governed MVP-01 services."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

import yaml

from mvp01.baselines.interface import BaselineInterpolator
from mvp01.baselines.linear import LinearInterpolator
from mvp01.baselines.nearest import NearestInterpolator
from mvp01.data.masks import apply_mask, create_mask
from mvp01.errors import Mvp01Error
from mvp01.governance.gates import load_and_validate_project_state
from mvp01.governance.models import Operation
from mvp01.governance.permissions import GateError, check_permission
from mvp01.metrics.reconstruction import evaluate_artifacts
from mvp01.provenance.ledger import read_events, verify_ledger
from mvp01.registry.store import get_record
from mvp01.scenario.query import QueryIntent, QueryRequest, QueryResult
from mvp01.scenario.render import render_slice
from mvp01.scenario.service import (
    scenario_compare_response,
    scenario_explain_response,
    scenario_generate_response,
    scenario_list_response,
    scenario_show_response,
    validate_scenario_config,
)


def _success(
    request: QueryRequest,
    machine_result: dict[str, object],
    human_explanation: str,
    suggested_actions: list[str] | None = None,
) -> QueryResult:
    return QueryResult(
        intent=request.intent,
        status="success",
        machine_result=machine_result,
        human_explanation=human_explanation,
        suggested_actions=suggested_actions or [],
    )


def _refusal(
    request: QueryRequest,
    reason: str,
    human_explanation: str,
    suggested_actions: list[str] | None = None,
) -> QueryResult:
    return QueryResult(
        intent=request.intent,
        status="refused",
        machine_result={"reason": reason},
        human_explanation=human_explanation,
        suggested_actions=suggested_actions or ["project_status", "check_permission"],
    )


def _failure(request: QueryRequest, exc: Exception) -> QueryResult:
    return QueryResult(
        intent=request.intent,
        status="error",
        machine_result={"error": str(exc)},
        human_explanation=f"The request could not be completed: {exc}",
        suggested_actions=["show_provenance", "project_status"],
    )


def _required(value: str | None, name: str) -> str:
    if value is None or value == "":
        raise Mvp01Error(f"{name} is required for this intent.")
    return value


def _operation(value: str | None) -> Operation:
    if value is None:
        raise Mvp01Error("operation is required for this intent.")
    return Operation(value)


def _read_metrics(report_artifact_id: str) -> dict[str, Any]:
    record = get_record(report_artifact_id)
    return cast(dict[str, Any], json.loads(record.path.read_text(encoding="utf-8")))


def _temporary_gap_config(request: QueryRequest, reference_artifact_id: str) -> Path:
    path = Path("data/temporary") / (
        f"aurora-gap-{reference_artifact_id}-"
        f"{request.gap_width}x{request.gap_count}-{request.seed}.yaml"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    artifact_id = f"{reference_artifact_id}-gap-mask-{request.gap_width}x{request.gap_count}-v1"
    config = {
        "masks": [
            {
                "artifact_id": artifact_id,
                "width": request.gap_width,
                "count": request.gap_count,
                "border": request.border,
                "seed": request.seed,
                "created_by": "aurora-command-layer",
            }
        ]
    }
    path.write_text(yaml.safe_dump(config, sort_keys=True), encoding="utf-8")
    return path


def _run_baseline(method: str, observed_artifact_id: str, mask_artifact_id: str) -> str:
    if method == "linear":
        baseline: BaselineInterpolator = LinearInterpolator()
    elif method == "nearest":
        baseline = NearestInterpolator()
    else:
        raise Mvp01Error(f"Unsupported baseline method: {method}")
    baseline.fit(observed_artifact_id, mask_artifact_id)
    return baseline.predict(observed_artifact_id, mask_artifact_id).prediction_artifact_id


def execute_query(request: QueryRequest) -> QueryResult:
    """Execute a structured Aurora query through governed MVP-01 services."""

    try:
        if request.intent is QueryIntent.PROJECT_STATUS:
            state = load_and_validate_project_state()
            result = {
                "project_id": state.project_id,
                "project_version": state.project_version,
                "gate_a_approved": state.gate_a.approved,
                "gate_b_approved": state.gate_b.approved,
            }
            return _success(
                request,
                result,
                "MVP-01 is operating with the recorded project gate state.",
                ["list_scenarios", "check_permission"],
            )

        if request.intent is QueryIntent.LIST_SCENARIOS:
            scenarios = scenario_list_response()
            return _success(
                request,
                {"scenarios": scenarios},
                f"{len(scenarios)} synthetic scenario families are registered.",
                ["explain_scenario", "compare_scenarios", "generate_scenario"],
            )

        if request.intent in {QueryIntent.SHOW_SCENARIO, QueryIntent.DESCRIBE_SCENARIO}:
            scenario_id = _required(request.scenario_id, "scenario_id")
            return _success(
                request,
                scenario_show_response(scenario_id),
                f"Scenario {scenario_id} is registered and uses synthetic-only metadata.",
                ["explain_scenario", "generate_scenario", "compare_scenarios"],
            )

        if request.intent is QueryIntent.EXPLAIN_SCENARIO:
            scenario_id = _required(request.scenario_id, "scenario_id")
            explained = scenario_explain_response(scenario_id)
            return _success(
                request,
                explained,
                str(explained["summary"]),
                ["generate_scenario", "compare_scenarios"],
            )

        if request.intent is QueryIntent.VALIDATE_SCENARIO:
            config_path = Path(_required(request.config_path, "config_path"))
            parsed = validate_scenario_config(config_path)
            return _success(
                request,
                parsed.model_dump(mode="json"),
                "The scenario contract is valid and remains synthetic-only.",
                ["generate_scenario"],
            )

        if request.intent is QueryIntent.GENERATE_SCENARIO:
            scenario_id = _required(request.scenario_id, "scenario_id")
            generated = scenario_generate_response(scenario_id)
            return _success(
                request,
                generated,
                f"Generated {scenario_id} and its available synthetic truth artifacts.",
                ["create_gap", "show_provenance"],
            )

        if request.intent is QueryIntent.COMPARE_SCENARIOS:
            left = _required(request.left_scenario_id, "left_scenario_id")
            right = _required(request.right_scenario_id, "right_scenario_id")
            compared = scenario_compare_response(left, right)
            return _success(
                request,
                compared,
                f"Compared {left} and {right}; differences are reported from scenario contracts.",
                ["explain_scenario", "generate_scenario"],
            )

        if request.intent is QueryIntent.CREATE_GAP:
            reference_id = _required(request.reference_artifact_id, "reference_artifact_id")
            config_path = _temporary_gap_config(request, reference_id)
            mask_ids = create_mask(reference_id, config_path)
            observed_id = apply_mask(reference_id, mask_ids[0])
            return _success(
                request,
                {
                    "reference_artifact_id": reference_id,
                    "mask_artifact_ids": mask_ids,
                    "observed_artifact_id": observed_id,
                    "config_path": str(config_path),
                },
                (
                    f"Created a deterministic {request.gap_width}-crossline synthetic gap "
                    "and observed volume."
                ),
                ["run_baseline", "show_provenance"],
            )

        if request.intent is QueryIntent.RUN_BASELINE:
            method = request.method or "linear"
            observed_id = _required(request.observed_artifact_id, "observed_artifact_id")
            mask_id = _required(request.mask_artifact_id, "mask_artifact_id")
            prediction_id = _run_baseline(method, observed_id, mask_id)
            return _success(
                request,
                {
                    "method": method,
                    "observed_artifact_id": observed_id,
                    "mask_artifact_id": mask_id,
                    "prediction_artifact_id": prediction_id,
                },
                f"Ran {method} reconstruction on the synthetic observed volume.",
                ["compare_reconstructions", "show_provenance"],
            )

        if request.intent is QueryIntent.COMPARE_RECONSTRUCTIONS:
            reference_id = _required(request.reference_artifact_id, "reference_artifact_id")
            mask_id = _required(request.mask_artifact_id, "mask_artifact_id")
            left_prediction = _required(
                request.left_prediction_artifact_id, "left_prediction_artifact_id"
            )
            right_prediction = _required(
                request.right_prediction_artifact_id, "right_prediction_artifact_id"
            )
            left_report = evaluate_artifacts(reference_id, left_prediction, mask_id)
            right_report = evaluate_artifacts(reference_id, right_prediction, mask_id)
            left_metrics = _read_metrics(left_report)["metrics"]
            right_metrics = _read_metrics(right_report)["metrics"]
            left_rmse = float(left_metrics["masked_rmse"])
            right_rmse = float(right_metrics["masked_rmse"])
            winner = left_prediction if left_rmse <= right_rmse else right_prediction
            return _success(
                request,
                {
                    "left_report_id": left_report,
                    "right_report_id": right_report,
                    "left_metrics": left_metrics,
                    "right_metrics": right_metrics,
                    "winner_by_masked_rmse": winner,
                },
                (
                    f"{winner} has the lower masked RMSE for this synthetic gap. "
                    "This is benchmark-mechanics evidence, not field validation."
                ),
                ["show_provenance", "verify_provenance"],
            )

        if request.intent is QueryIntent.RENDER_ARTIFACT:
            artifact_id = _required(request.reference_artifact_id, "reference_artifact_id")
            render_id = render_slice(
                artifact_id,
                axis=request.axis,
                index=request.index,
                overlay_artifact_id=request.overlay_artifact_id,
            )
            return _success(
                request,
                {"render_artifact_id": render_id, "source_artifact_id": artifact_id},
                "Rendered and registered a diagnostic synthetic visual artifact.",
                ["show_provenance"],
            )

        if request.intent in {QueryIntent.SHOW_PROVENANCE, QueryIntent.VERIFY_PROVENANCE}:
            if request.intent is QueryIntent.VERIFY_PROVENANCE:
                verify_ledger()
                return _success(
                    request,
                    {"verified": True},
                    "The provenance ledger hash chain verified successfully.",
                    ["show_provenance"],
                )
            event_or_artifact_id = _required(request.event_or_artifact_id, "event_or_artifact_id")
            matches = [
                event.model_dump(mode="json")
                for event in read_events()
                if event.event_id == event_or_artifact_id
                or event_or_artifact_id in event.output_artifact_ids
            ]
            if not matches:
                raise Mvp01Error(f"No provenance event found for {event_or_artifact_id}")
            return _success(
                request,
                {"events": matches},
                f"Found {len(matches)} provenance event(s) for {event_or_artifact_id}.",
                ["verify_provenance"],
            )

        if request.intent is QueryIntent.CHECK_PERMISSION:
            operation = _operation(request.operation)
            check_permission(operation, caller="aurora.command_layer")
            return _success(
                request,
                {"operation": operation.value, "permitted": True},
                f"Operation {operation.value} is currently permitted.",
            )

        if request.intent is QueryIntent.EXPLAIN_REFUSAL:
            operation = _operation(request.operation)
            try:
                check_permission(operation, caller="aurora.command_layer")
            except GateError as exc:
                return _refusal(
                    request,
                    str(exc),
                    (
                        f"Request refused. {operation.value} is controlled by the MVP-01 gate "
                        "system and the required approval is not currently valid."
                    ),
                    ["project_status"],
                )
            return _success(
                request,
                {"operation": operation.value, "permitted": True},
                f"Operation {operation.value} is not currently refused by gate policy.",
            )

        raise Mvp01Error(f"Unsupported Aurora intent: {request.intent}")
    except GateError as exc:
        return _refusal(
            request,
            str(exc),
            f"Request refused by governance policy: {exc}",
            ["explain_refusal", "project_status"],
        )
    except Exception as exc:
        return _failure(request, exc)
