"""Experiment record models."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ExperimentRecord(BaseModel):
    """Local Phase-0 experiment record."""

    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    reference_artifact: str | None
    observed_artifact: str
    gap_mask_artifact: str
    prediction_artifact: str
    baseline_name: str
    baseline_version: str
    baseline_parameters: dict[str, Any]
    dataset_version: str
    configuration_checksums: dict[str, str]
    random_seed: int | None
    code_commit: str
    environment_hash: str
    metrics: dict[str, Any]
    failure_status: str | None
    abstention_count: int
    start_timestamp: datetime
    end_timestamp: datetime
    provenance_event_ids: list[str]
