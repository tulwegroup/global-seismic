"""Data contracts for model-ready volumes."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SUPPORTED_DTYPES = {"float32", "bool"}
LOCAL_SYNTHETIC_CRS = "LOCAL_SYNTHETIC_CARTESIAN"


class VolumeMetadata(BaseModel):
    """Metadata required for every volume-like artifact."""

    model_config = ConfigDict(extra="forbid")

    dataset_id: str
    artifact_id: str
    name: str
    dimensions: list[str]
    shape: list[int]
    spacing: list[float]
    origin: list[float]
    coordinate_reference: str
    data_type: Literal["float32", "bool"]
    fill_value: float | bool | None
    amplitude_status: str
    source_checksum_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    derivation_category: str
    license_policy_id: str
    conversion_version: str
    created_at: datetime
    created_by: str

    @field_validator("dimensions")
    @classmethod
    def dimensions_unique(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("Dimensions must be unique.")
        return value

    @field_validator("shape")
    @classmethod
    def shape_positive(cls, value: list[int]) -> list[int]:
        if any(item <= 0 for item in value):
            raise ValueError("Shape values must be positive.")
        return value

    @field_validator("spacing")
    @classmethod
    def spacing_positive(cls, value: list[float]) -> list[float]:
        if any(item <= 0 for item in value):
            raise ValueError("Spacing values must be positive.")
        return value

    @model_validator(mode="after")
    def validate_lengths_and_synthetic(self) -> VolumeMetadata:
        size = len(self.dimensions)
        if len(self.shape) != size or len(self.spacing) != size or len(self.origin) != size:
            raise ValueError("dimensions, shape, spacing and origin lengths must match.")
        if self.derivation_category == "D4" and self.coordinate_reference != LOCAL_SYNTHETIC_CRS:
            raise ValueError("Synthetic coordinates must use LOCAL_SYNTHETIC_CARTESIAN.")
        if self.coordinate_reference.upper().startswith("EPSG"):
            raise ValueError("Synthetic coordinates must not claim a real-world EPSG code.")
        return self
