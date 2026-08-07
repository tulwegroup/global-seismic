"""Chat-ready query contracts for synthetic scenario operations."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class QueryIntent(StrEnum):
    """Stable intents for future conversational tools."""

    PROJECT_STATUS = "project_status"
    LIST_SCENARIOS = "list_scenarios"
    SHOW_SCENARIO = "show_scenario"
    EXPLAIN_SCENARIO = "explain_scenario"
    DESCRIBE_SCENARIO = "describe_scenario"
    GENERATE_SCENARIO = "generate_scenario"
    VALIDATE_SCENARIO = "validate_scenario"
    COMPARE_SCENARIOS = "compare_scenarios"
    CREATE_GAP = "create_gap"
    RUN_BASELINE = "run_baseline"
    COMPARE_RECONSTRUCTIONS = "compare_reconstructions"
    COMPARE_RESULTS = "compare_results"
    SHOW_PROVENANCE = "show_provenance"
    VERIFY_PROVENANCE = "verify_provenance"
    CHECK_PERMISSION = "check_permission"
    EXPLAIN_REFUSAL = "explain_refusal"
    RENDER_ARTIFACT = "render_artifact"


class QueryRequest(BaseModel):
    """Structured request for a future chat layer."""

    model_config = ConfigDict(extra="forbid")

    intent: QueryIntent
    scenario_id: str | None = None
    left_scenario_id: str | None = None
    right_scenario_id: str | None = None
    config_path: str | None = None
    reference_artifact_id: str | None = None
    mask_artifact_id: str | None = None
    observed_artifact_id: str | None = None
    prediction_artifact_id: str | None = None
    left_prediction_artifact_id: str | None = None
    right_prediction_artifact_id: str | None = None
    event_or_artifact_id: str | None = None
    operation: str | None = None
    method: str | None = None
    axis: str = "inline"
    index: int | None = None
    overlay_artifact_id: str | None = None
    gap_width: int = Field(default=8, gt=0)
    gap_count: int = Field(default=1, gt=0)
    border: int = Field(default=4, ge=0)
    seed: int = 909


class QueryResult(BaseModel):
    """Structured result returned to a future chat layer."""

    model_config = ConfigDict(extra="forbid")

    intent: QueryIntent
    status: str
    machine_result: dict[str, object]
    human_explanation: str
    suggested_actions: list[str] = Field(default_factory=list)
