"""AOI synthetic scenario schemas."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mvp01.data.contracts import LOCAL_SYNTHETIC_CRS


class Difficulty(StrEnum):
    """Scenario difficulty levels."""

    EASY = "easy"
    MODERATE = "moderate"
    HARD = "hard"
    ADVERSARIAL = "adversarial"


class AoiDefinition(BaseModel):
    """Synthetic AOI definition."""

    model_config = ConfigDict(extra="forbid")

    name: str
    coordinate_reference: str = LOCAL_SYNTHETIC_CRS
    extent_m: list[float]
    depth_or_time_domain: str = "time"

    @field_validator("extent_m")
    @classmethod
    def extent_positive(cls, value: list[float]) -> list[float]:
        if len(value) != 2 or any(item <= 0 for item in value):
            raise ValueError("AOI extent_m must contain two positive values.")
        return value

    @model_validator(mode="after")
    def validate_synthetic_coordinates(self) -> AoiDefinition:
        if self.coordinate_reference != LOCAL_SYNTHETIC_CRS:
            raise ValueError("Synthetic AOIs must use LOCAL_SYNTHETIC_CARTESIAN.")
        if self.depth_or_time_domain not in {"time", "depth"}:
            raise ValueError("depth_or_time_domain must be 'time' or 'depth'.")
        return self


class GeologicalContext(BaseModel):
    """High-level synthetic geological context."""

    model_config = ConfigDict(extra="forbid")

    province_type: str
    structural_style: str
    depositional_system: str
    complexity: str


class ScenarioRegistryEntry(BaseModel):
    """Registry entry for a synthetic scenario config."""

    model_config = ConfigDict(extra="forbid")

    scenario_id: str
    family: str
    title: str
    config_path: Path
    description: str


class ScenarioRegistry(BaseModel):
    """Scenario registry file."""

    model_config = ConfigDict(extra="forbid")

    scenarios: list[ScenarioRegistryEntry]


class SyntheticScenarioConfig(BaseModel):
    """Machine-readable AOI synthetic scenario contract."""

    model_config = ConfigDict(extra="allow")

    dataset_id: str
    artifact_id: str
    name: str
    scenario_id: str | None = None
    family: str | None = None
    difficulty: Difficulty = Difficulty.MODERATE
    aoi: AoiDefinition | None = None
    geological_context: GeologicalContext | None = None
    shape: list[int]
    spacing: list[float]
    origin: list[float]
    seed: int
    reflector_times: list[int]
    noise_std: float = Field(ge=0.0)
    scenario: dict[str, object] | None = None
    created_by: str

    @field_validator("shape")
    @classmethod
    def shape_three_positive(cls, value: list[int]) -> list[int]:
        if len(value) != 3 or any(item <= 0 for item in value):
            raise ValueError("shape must contain three positive integers.")
        return value

    @field_validator("spacing", "origin")
    @classmethod
    def vector_three(cls, value: list[float]) -> list[float]:
        if len(value) != 3:
            raise ValueError("spacing and origin must contain three values.")
        return value

    @field_validator("spacing")
    @classmethod
    def spacing_positive(cls, value: list[float]) -> list[float]:
        if any(item <= 0 for item in value):
            raise ValueError("spacing values must be positive.")
        return value

    @field_validator("reflector_times")
    @classmethod
    def reflector_times_inside_volume(cls, value: list[int]) -> list[int]:
        if not value:
            raise ValueError("At least one reflector time is required.")
        if any(item < 0 for item in value):
            raise ValueError("reflector_times must be non-negative.")
        return value

    @model_validator(mode="after")
    def validate_reflectors_and_aoi_extent(self) -> SyntheticScenarioConfig:
        if max(self.reflector_times) >= self.shape[2]:
            raise ValueError("reflector_times must be inside the vertical sample range.")
        if self.aoi is not None:
            implied_extent = [
                float(self.shape[0]) * float(self.spacing[0]),
                float(self.shape[1]) * float(self.spacing[1]),
            ]
            if any(value <= 0 for value in implied_extent):
                raise ValueError("AOI implied extent must be positive.")
        return self
