"""Chat-ready query contracts for synthetic scenario operations."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class QueryIntent(StrEnum):
    """Stable intents for future conversational tools."""

    PROJECT_STATUS = "project_status"
    LIST_SCENARIOS = "list_scenarios"
    DESCRIBE_SCENARIO = "describe_scenario"
    GENERATE_SCENARIO = "generate_scenario"
    COMPARE_SCENARIOS = "compare_scenarios"
    CREATE_GAP = "create_gap"
    RUN_BASELINE = "run_baseline"
    COMPARE_RESULTS = "compare_results"
    SHOW_PROVENANCE = "show_provenance"
    CHECK_PERMISSION = "check_permission"


class QueryRequest(BaseModel):
    """Structured request for a future chat layer."""

    model_config = ConfigDict(extra="forbid")

    intent: QueryIntent
    scenario_id: str | None = None
    left_scenario_id: str | None = None
    right_scenario_id: str | None = None


class QueryResult(BaseModel):
    """Structured result returned to a future chat layer."""

    model_config = ConfigDict(extra="forbid")

    intent: QueryIntent
    status: str
    payload: dict[str, object]
