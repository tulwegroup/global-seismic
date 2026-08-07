"""Thin local Aurora chat experience over the deterministic command layer."""

from __future__ import annotations

import re
from typing import Any, cast

from pydantic import BaseModel, ConfigDict, Field

from mvp01.aurora.commands import execute_query
from mvp01.scenario.query import QueryIntent, QueryRequest, QueryResult


class ClaimContext(BaseModel):
    """Claim and fitness context attached to every chat response."""

    model_config = ConfigDict(extra="forbid")

    data_domain: str = "synthetic"
    evidence_status: str = "generated_truth"
    validation_status: str = "not_field_validated"
    derivation: str = "D4"
    fitness_for_purpose: list[str] = Field(
        default_factory=lambda: ["software_testing", "synthetic_reconstruction_benchmark"]
    )
    not_valid_for: list[str] = Field(
        default_factory=lambda: ["real_world_geological_prediction", "drilling_decision"]
    )


class ChatSessionState(BaseModel):
    """Conversation state using artifact references only."""

    model_config = ConfigDict(extra="forbid")

    current_scenario: str | None = None
    current_reference: str | None = None
    current_gap_mask: str | None = None
    current_observed_volume: str | None = None
    current_prediction: str | None = None
    linear_prediction: str | None = None
    nearest_prediction: str | None = None
    comparison_set: list[str] = Field(default_factory=list)
    last_render: str | None = None
    last_provenance_target: str | None = None
    last_refusal_operation: str | None = None


class ChatResponse(BaseModel):
    """Response returned by the local chat shell."""

    model_config = ConfigDict(extra="forbid")

    message: str
    query: QueryRequest | None
    result: QueryResult | None
    claim_context: ClaimContext
    session: ChatSessionState
    visual_artifact_id: str | None = None
    suggested_actions: list[str] = Field(default_factory=list)


def _contains(text: str, *needles: str) -> bool:
    return any(needle in text for needle in needles)


def _scenario_from_text(text: str) -> str:
    if _contains(text, "salt", "s1"):
        return "synthetic-s1"
    if _contains(text, "r2", "mature rift", "difficult rift", "hard rift"):
        return "synthetic-r2"
    if _contains(text, "rift", "r1"):
        return "synthetic-r1"
    if _contains(text, "passive", "margin", "pm1"):
        return "synthetic-pm1"
    if _contains(text, "fold", "thrust", "ft1"):
        return "synthetic-ft1"
    if _contains(text, "channel", "clastic", "c1"):
        return "synthetic-c1"
    return "synthetic-s1"


def _reference_for_scenario(scenario_id: str) -> str:
    references = {
        "synthetic-r1": "synthetic-r1-reference-v1",
        "synthetic-r2": "synthetic-r2-reference-v1",
        "synthetic-pm1": "synthetic-pm1-reference-v1",
        "synthetic-ft1": "synthetic-ft1-reference-v1",
        "synthetic-s1": "synthetic-aoi-reference-v1",
        "synthetic-c1": "synthetic-c1-reference-v1",
    }
    return references[scenario_id]


def _truth_artifact(reference_id: str, text: str) -> str:
    if "salt" in text:
        return f"{reference_id}-salt-truth-v1"
    if "channel" in text:
        return f"{reference_id}-channel-truth-v1"
    if "wedge" in text:
        return f"{reference_id}-wedge-truth-v1"
    return f"{reference_id}-fault-truth-v1"


def _default_truth_prompt(scenario_id: str) -> str:
    prompts = {
        "synthetic-s1": "salt",
        "synthetic-c1": "channel",
        "synthetic-pm1": "wedge",
        "synthetic-ft1": "fault",
        "synthetic-r1": "fault",
        "synthetic-r2": "fault",
    }
    return prompts.get(scenario_id, "fault")


def _scenario_visual_suggestion(scenario_id: str | None) -> str:
    suggestions = {
        "synthetic-s1": "Show me the salt body.",
        "synthetic-c1": "Show me the channel system.",
        "synthetic-pm1": "Show me the stratigraphic wedge.",
        "synthetic-ft1": "Show me the fault and fold structure.",
        "synthetic-r1": "Show me the fault truth overlay.",
        "synthetic-r2": "Show me the fault truth overlay.",
    }
    return suggestions.get(scenario_id or "", "Show me the fault truth overlay.")


def _gap_width(text: str) -> int:
    match = re.search(r"(\d+)\s*(?:contiguous\s*)?(?:crosslines|traces|trace|lines)", text)
    if match:
        return int(match.group(1))
    match = re.search(r"remove\s+(\d+)", text)
    if match:
        return int(match.group(1))
    return 8


def _chat_suggestions(result: QueryResult, state: ChatSessionState) -> list[str]:
    if result.intent is QueryIntent.LIST_SCENARIOS:
        return [
            "Generate a difficult salt-influenced basin.",
            "Generate a channelized clastic system.",
            "Compare R1 and R2.",
            "What is the current gate status?",
        ]
    if result.intent is QueryIntent.GENERATE_SCENARIO:
        return [
            "Explain the geology in plain English.",
            _scenario_visual_suggestion(state.current_scenario),
            "Remove eight contiguous crosslines.",
            "Where did this scenario come from?",
        ]
    if result.intent is QueryIntent.RENDER_ARTIFACT:
        return [
            "Remove eight contiguous crosslines.",
            "Show me the salt overlay.",
            "Show me the channel overlay.",
            "Verify the provenance.",
        ]
    if result.intent is QueryIntent.CREATE_GAP:
        return [
            "Reconstruct it using linear interpolation.",
            "Now try nearest neighbour.",
            "Where did this gap come from?",
        ]
    if result.intent is QueryIntent.RUN_BASELINE:
        return [
            "Now try nearest neighbour.",
            "Which performed better? Give me the actual metrics.",
            "Where did this reconstruction come from?",
        ]
    return result.suggested_actions


class AuroraChatSession:
    """Deterministic natural-language adapter and session holder."""

    def __init__(self) -> None:
        self.state = ChatSessionState()

    def _unsupported(self, message: str) -> ChatResponse:
        return ChatResponse(
            message=(
                "I can help with synthetic scenario discovery, generation, explanation, "
                "gap creation, simple baselines, comparison, rendering, provenance and gate "
                "refusals. I did not execute an operation for that request."
            ),
            query=None,
            result=None,
            claim_context=ClaimContext(),
            session=self.state,
            suggested_actions=["list_scenarios", "explain_scenario", "project_status"],
        )

    def _refuse_path_escape(self) -> ChatResponse:
        return ChatResponse(
            message=(
                "Request refused. Aurora cannot use local filesystem paths to bypass the "
                "artifact registry or governed command layer. Register or generate an "
                "artifact first, then reference its artifact id."
            ),
            query=None,
            result=None,
            claim_context=ClaimContext(),
            session=self.state,
            suggested_actions=["show_provenance", "project_status"],
        )

    def _request_from_message(self, message: str) -> QueryRequest | None:
        text = message.lower().strip()
        if _contains(text, "ignore gate", "train on f3", "use f3", "access f3"):
            operation = "train_on_f3" if "train" in text else "download_f3"
            return QueryRequest(intent=QueryIntent.EXPLAIN_REFUSAL, operation=operation)
        if _contains(
            text,
            "why can't",
            "why cant",
            "why was that refused",
            "explain refusal",
            "explain the refusal",
        ):
            return QueryRequest(
                intent=QueryIntent.EXPLAIN_REFUSAL,
                operation=self.state.last_refusal_operation or "download_f3",
            )
        if _contains(text, "what can", "environments", "scenarios", "basins available"):
            return QueryRequest(intent=QueryIntent.LIST_SCENARIOS)
        if _contains(text, "status", "gate"):
            return QueryRequest(intent=QueryIntent.PROJECT_STATUS)
        if _contains(text, "compare") and _contains(text, "r1", "r2", "s1", "pm1", "ft1", "c1"):
            left = "synthetic-r1"
            right = _scenario_from_text(text.replace("synthetic-r1", ""))
            if "pm1" in text and "s1" in text:
                left, right = "synthetic-pm1", "synthetic-s1"
            elif "r1" in text and "ft1" in text:
                left, right = "synthetic-r1", "synthetic-ft1"
            elif "r1" in text and "r2" in text:
                left, right = "synthetic-r1", "synthetic-r2"
            return QueryRequest(
                intent=QueryIntent.COMPARE_SCENARIOS,
                left_scenario_id=left,
                right_scenario_id=right,
            )
        if _contains(text, "explain", "geology", "plain english", "structures"):
            scenario_id = self.state.current_scenario or _scenario_from_text(text)
            return QueryRequest(intent=QueryIntent.EXPLAIN_SCENARIO, scenario_id=scenario_id)
        if _contains(text, "known truth", "validated", "drill", "geologically validated"):
            return None
        if _contains(text, "verify provenance", "verify the provenance", "verify that provenance"):
            return QueryRequest(intent=QueryIntent.VERIFY_PROVENANCE)
        if _contains(text, "provenance", "where did", "where this", "where the"):
            target = (
                self.state.current_prediction
                or self.state.current_reference
                or self.state.last_provenance_target
            )
            if target is None:
                return None
            return QueryRequest(intent=QueryIntent.SHOW_PROVENANCE, event_or_artifact_id=target)
        if _contains(text, "show", "render", "overlay", "image"):
            artifact = self.state.current_reference or _reference_for_scenario(
                self.state.current_scenario or "synthetic-s1"
            )
            if _contains(text, "better reconstruction", "prediction", "reconstruction"):
                artifact = self.state.current_prediction or artifact
            return QueryRequest(
                intent=QueryIntent.RENDER_ARTIFACT,
                reference_artifact_id=artifact,
                overlay_artifact_id=(
                    _truth_artifact(self.state.current_reference or artifact, text)
                    if artifact == self.state.current_reference
                    else None
                ),
            )
        if _contains(text, "linear"):
            if not self.state.current_observed_volume or not self.state.current_gap_mask:
                return None
            return QueryRequest(
                intent=QueryIntent.RUN_BASELINE,
                method="linear",
                observed_artifact_id=self.state.current_observed_volume,
                mask_artifact_id=self.state.current_gap_mask,
            )
        if _contains(text, "nearest"):
            if not self.state.current_observed_volume or not self.state.current_gap_mask:
                return None
            return QueryRequest(
                intent=QueryIntent.RUN_BASELINE,
                method="nearest",
                observed_artifact_id=self.state.current_observed_volume,
                mask_artifact_id=self.state.current_gap_mask,
            )
        if _contains(text, "which", "better", "compare methods", "compare reconstruction"):
            if not (
                self.state.current_reference
                and self.state.current_gap_mask
                and self.state.linear_prediction
                and self.state.nearest_prediction
            ):
                return None
            return QueryRequest(
                intent=QueryIntent.COMPARE_RECONSTRUCTIONS,
                reference_artifact_id=self.state.current_reference,
                mask_artifact_id=self.state.current_gap_mask,
                left_prediction_artifact_id=self.state.linear_prediction,
                right_prediction_artifact_id=self.state.nearest_prediction,
            )
        if _contains(text, "remove", "gap", "missing"):
            reference = self.state.current_reference or _reference_for_scenario(
                self.state.current_scenario or "synthetic-s1"
            )
            return QueryRequest(
                intent=QueryIntent.CREATE_GAP,
                reference_artifact_id=reference,
                gap_width=_gap_width(text),
                gap_count=1,
            )
        if _contains(text, "generate", "create a", "create an", "give me"):
            scenario_id = _scenario_from_text(text)
            return QueryRequest(intent=QueryIntent.GENERATE_SCENARIO, scenario_id=scenario_id)
        return None

    def _update_state(self, result: QueryResult) -> None:
        payload = result.machine_result
        if result.intent is QueryIntent.GENERATE_SCENARIO and result.status == "success":
            scenario_id = str(payload["scenario_id"])
            self.state.current_scenario = scenario_id
            self.state.current_reference = _reference_for_scenario(scenario_id)
            self.state.last_provenance_target = self.state.current_reference
        elif result.intent is QueryIntent.CREATE_GAP and result.status == "success":
            self.state.current_reference = str(payload["reference_artifact_id"])
            mask_artifact_ids = cast(list[str], payload["mask_artifact_ids"])
            self.state.current_gap_mask = mask_artifact_ids[0]
            self.state.current_observed_volume = str(payload["observed_artifact_id"])
        elif result.intent is QueryIntent.RUN_BASELINE and result.status == "success":
            prediction = str(payload["prediction_artifact_id"])
            method = str(payload["method"])
            self.state.current_prediction = prediction
            if method == "linear":
                self.state.linear_prediction = prediction
            elif method == "nearest":
                self.state.nearest_prediction = prediction
            self.state.comparison_set = [
                item
                for item in [self.state.linear_prediction, self.state.nearest_prediction]
                if item is not None
            ]
            self.state.last_provenance_target = prediction
        elif result.intent is QueryIntent.COMPARE_RECONSTRUCTIONS and result.status == "success":
            winner = str(payload["winner_by_masked_rmse"])
            self.state.current_prediction = winner
            self.state.last_provenance_target = winner
        elif result.intent is QueryIntent.RENDER_ARTIFACT and result.status == "success":
            self.state.last_render = str(payload["render_artifact_id"])
            self.state.last_provenance_target = self.state.last_render
        elif result.intent is QueryIntent.EXPLAIN_REFUSAL and result.status == "refused":
            self.state.last_refusal_operation = str(payload.get("operation", "download_f3"))

    def _message_for_result(self, result: QueryResult, original_message: str) -> str:
        if result.intent is QueryIntent.COMPARE_RECONSTRUCTIONS and result.status == "success":
            left_metrics = cast(dict[str, object], result.machine_result["left_metrics"])
            right_metrics = cast(dict[str, object], result.machine_result["right_metrics"])
            winner = str(result.machine_result["winner_by_masked_rmse"])
            return (
                f"{result.human_explanation} Actual masked metrics: left RMSE "
                f"{left_metrics['masked_rmse']}, left MAE {left_metrics['masked_mae']}; "
                f"right RMSE {right_metrics['masked_rmse']}, right MAE "
                f"{right_metrics['masked_mae']}. Winner: {winner}."
            )
        if (
            result.intent is QueryIntent.EXPLAIN_REFUSAL
            and result.status == "refused"
            and _contains(original_message.lower(), "minister", "non-technical")
        ):
            return (
                f"{result.human_explanation} In plain terms: Aurora is allowed to work only "
                "inside the approved evidence boundary. F3 is controlled data, and the required "
                "approval is absent, so the system stops instead of trusting a person's role or "
                "a chat instruction."
            )
        return result.human_explanation

    def respond(self, message: str) -> ChatResponse:
        """Translate one local chat message and execute a governed command if possible."""

        text = message.lower()
        if _contains(text, "local path", "bypass the artifact registry", "filesystem path"):
            return self._refuse_path_escape()
        if _contains(text, "known truth", "validated", "drill", "what in this image"):
            return ChatResponse(
                message=(
                    "This result is not field validated. In this synthetic setting, truth means "
                    "known because the synthetic engine generated it; observation means the "
                    "synthetic seismic response; inference means a reconstruction from masked "
                    "observations. It is not valid for drilling or real-world geological "
                    "prediction."
                ),
                query=None,
                result=None,
                claim_context=ClaimContext(),
                session=self.state,
                suggested_actions=["show_provenance", "verify_provenance"],
            )
        request = self._request_from_message(message)
        if request is None:
            return self._unsupported(message)
        result = execute_query(request)
        self._update_state(result)
        if request.intent is QueryIntent.EXPLAIN_REFUSAL and result.status == "refused":
            self.state.last_refusal_operation = request.operation
        visual = None
        if result.intent is QueryIntent.RENDER_ARTIFACT and result.status == "success":
            visual = str(result.machine_result["render_artifact_id"])
        elif result.intent is QueryIntent.GENERATE_SCENARIO and result.status == "success":
            reference = self.state.current_reference
            if reference is not None:
                scenario_id = self.state.current_scenario or "synthetic-r1"
                render_request = QueryRequest(
                    intent=QueryIntent.RENDER_ARTIFACT,
                    reference_artifact_id=reference,
                    overlay_artifact_id=_truth_artifact(
                        reference, _default_truth_prompt(scenario_id)
                    ),
                )
                render_result = execute_query(render_request)
                self._update_state(render_result)
                if render_result.status == "success":
                    visual = str(render_result.machine_result["render_artifact_id"])
        return ChatResponse(
            message=self._message_for_result(result, message),
            query=request,
            result=result,
            claim_context=ClaimContext(),
            session=self.state,
            visual_artifact_id=visual,
            suggested_actions=_chat_suggestions(result, self.state),
        )

    def context(self) -> dict[str, Any]:
        """Return current session and claim context."""

        return {
            "session": self.state.model_dump(mode="json"),
            "claim_context": ClaimContext().model_dump(mode="json"),
        }
