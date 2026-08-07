"""Scenario service layer for CLI and future chat tools."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from mvp01.data.synthetic import generate_from_config
from mvp01.provenance.checksums import canonical_sha256
from mvp01.scenario.models import SyntheticScenarioConfig
from mvp01.scenario.registry import get_scenario, list_scenarios


def load_scenario_config(config_path: Path) -> SyntheticScenarioConfig:
    """Load and validate a synthetic scenario config."""

    return SyntheticScenarioConfig.model_validate(
        yaml.safe_load(config_path.read_text(encoding="utf-8"))
    )


def validate_scenario_config(config_path: Path) -> SyntheticScenarioConfig:
    """Validate a scenario config and return the parsed contract."""

    return load_scenario_config(config_path)


def scenario_list_response() -> list[dict[str, str]]:
    """Return registered scenarios as structured data."""

    return [
        {
            "scenario_id": entry.scenario_id,
            "family": entry.family,
            "title": entry.title,
            "description": entry.description,
        }
        for entry in list_scenarios()
    ]


def scenario_show_response(scenario_id: str) -> dict[str, Any]:
    """Return registry and config details for one scenario."""

    entry = get_scenario(scenario_id)
    config = load_scenario_config(entry.config_path)
    checksum, _ = canonical_sha256(entry.config_path)
    return {
        "scenario_id": entry.scenario_id,
        "family": entry.family,
        "title": entry.title,
        "config_path": str(entry.config_path),
        "config_sha256": checksum,
        "difficulty": config.difficulty.value,
        "aoi": config.aoi.model_dump(mode="json") if config.aoi else None,
        "geological_context": (
            config.geological_context.model_dump(mode="json") if config.geological_context else None
        ),
        "artifact_id": config.artifact_id,
        "dataset_id": config.dataset_id,
        "shape": config.shape,
        "spacing": config.spacing,
    }


def scenario_explain_response(scenario_id: str) -> dict[str, Any]:
    """Return a chat-ready scenario explanation."""

    details = scenario_show_response(scenario_id)
    context = details.get("geological_context") or {}
    aoi = details.get("aoi") or {}
    summary = (
        f"{details['title']} is a synthetic-only {context.get('province_type', 'geological')} "
        f"scenario with {context.get('structural_style', 'abstract')} structure and "
        f"{context.get('depositional_system', 'synthetic')} depositional character. "
        f"It uses {aoi.get('coordinate_reference', 'LOCAL_SYNTHETIC_CARTESIAN')} coordinates "
        "and is not derived from real seismic data."
    )
    return {"scenario_id": scenario_id, "summary": summary, "details": details}


def scenario_generate_response(scenario_id: str) -> dict[str, Any]:
    """Generate a scenario and truth artifacts."""

    entry = get_scenario(scenario_id)
    artifact_ids = generate_from_config(entry.config_path, include_truth=True)
    generated = [artifact_ids] if isinstance(artifact_ids, str) else artifact_ids
    return {"scenario_id": scenario_id, "generated_artifact_ids": generated}


def scenario_compare_response(left_id: str, right_id: str) -> dict[str, Any]:
    """Compare two registered scenario configs."""

    left = scenario_show_response(left_id)
    right = scenario_show_response(right_id)
    compared = ["family", "difficulty", "shape", "spacing", "geological_context"]
    differences = {
        key: {"left": left.get(key), "right": right.get(key)}
        for key in compared
        if left.get(key) != right.get(key)
    }
    return {"left": left_id, "right": right_id, "differences": differences}


def to_pretty_json(payload: object) -> str:
    """Serialize a response payload for CLI output."""

    return json.dumps(payload, indent=2, sort_keys=True)
