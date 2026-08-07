"""Synthetic scenario registry helpers."""

from __future__ import annotations

from pathlib import Path

import yaml

from mvp01.errors import Mvp01Error
from mvp01.scenario.models import ScenarioRegistry, ScenarioRegistryEntry

DEFAULT_REGISTRY = Path("configs/scenario_registry.yaml")


def load_registry(path: Path = DEFAULT_REGISTRY) -> ScenarioRegistry:
    """Load the scenario registry."""

    return ScenarioRegistry.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def list_scenarios(path: Path = DEFAULT_REGISTRY) -> list[ScenarioRegistryEntry]:
    """List registered scenario entries."""

    return load_registry(path).scenarios


def get_scenario(scenario_id: str, path: Path = DEFAULT_REGISTRY) -> ScenarioRegistryEntry:
    """Return one scenario registry entry."""

    for entry in list_scenarios(path):
        if entry.scenario_id == scenario_id:
            return entry
    raise Mvp01Error(f"Unknown scenario: {scenario_id}")
