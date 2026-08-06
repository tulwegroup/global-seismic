from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from mvp01.baselines.deferred import PocsInterpolator
from mvp01.baselines.linear import LinearInterpolator, linear_interpolate_array
from mvp01.baselines.nearest import nearest_interpolate_array
from mvp01.data.masks import apply_mask, create_gap_mask, create_mask
from mvp01.data.synthetic import generate_array, generate_from_config
from mvp01.data.zarr_adapter import read_metadata, read_volume_zarr
from mvp01.errors import MetricError, UnsupportedUncertaintyError
from mvp01.metrics.reconstruction import (
    masked_mae,
    masked_nrmse,
    masked_pearson,
    masked_rmse,
    slice_wise_ssim,
    spectral_correlation,
)


def test_synthetic_is_deterministic_and_valid(isolated_project) -> None:  # type: ignore[no-untyped-def]
    import yaml

    with Path("configs/synthetic_dataset.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    first, facts = generate_array(config)
    second, _ = generate_array(config)
    config["seed"] = 999
    third, _ = generate_array(config)
    assert np.array_equal(first, second)
    assert not np.array_equal(first, third)
    assert np.isfinite(first).all()
    assert first.shape == (24, 40, 64)
    assert facts["fault_mask_non_empty"]
    assert facts["channel_mask_non_empty"]


def test_aoi_synthetic_scenario_is_deterministic_and_synthetic_only(
    isolated_project,
) -> None:  # type: ignore[no-untyped-def]
    import yaml

    with Path("configs/synthetic_aoi_scenario.yaml").open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    first, facts = generate_array(config)
    second, _ = generate_array(config)
    assert np.array_equal(first, second)
    assert first.shape == (36, 48, 72)
    assert np.isfinite(first).all()
    assert facts["scenario_kind"] == "passive_margin_salt_and_channel"
    assert facts["fault_mask_non_empty"]
    assert facts["channel_mask_non_empty"]
    assert facts["salt_mask_non_empty"]
    assert facts["wedge_mask_non_empty"]
    assert facts["noise_zone_count"] == 1

    artifact_id = generate_from_config(Path("configs/synthetic_aoi_scenario.yaml"))
    data, _ = read_volume_zarr(Path(f"data/synthetic/{artifact_id}.zarr"))
    meta = read_metadata(Path(f"data/synthetic/{artifact_id}.metadata.json"))
    assert data.shape == first.shape
    assert meta.coordinate_reference == "LOCAL_SYNTHETIC_CARTESIAN"
    assert meta.license_policy_id == "synthetic-phase0"
    assert meta.derivation_category == "D4"


def test_mask_observed_zarr_roundtrip(isolated_project) -> None:  # type: ignore[no-untyped-def]
    reference_id = generate_from_config(Path("configs/synthetic_dataset.yaml"))
    created = create_mask(reference_id, Path("configs/gap_masks.yaml"))
    observed_id = apply_mask(reference_id, created[0])
    ref_data, ref_attrs = read_volume_zarr(Path(f"data/synthetic/{reference_id}.zarr"))
    obs_data, obs_attrs = read_volume_zarr(Path(f"data/synthetic/{observed_id}.zarr"))
    mask_data, _ = read_volume_zarr(Path(f"data/synthetic/{created[0]}.zarr"))
    assert ref_data.shape == obs_data.shape == mask_data.shape
    assert ref_attrs["coordinates"] == obs_attrs["coordinates"]
    assert np.isnan(obs_data[mask_data.astype(bool)]).all()
    assert np.array_equal(ref_data[~mask_data.astype(bool)], obs_data[~mask_data.astype(bool)])
    meta = read_metadata(Path(f"data/synthetic/{reference_id}.metadata.json"))
    assert meta.derivation_category == "D4"


def test_gap_mask_rules() -> None:
    mask = create_gap_mask((3, 12, 5), width=2, count=2, border=1, seed=1)
    assert mask.dtype == bool
    assert mask.shape == (3, 12, 5)
    xls = np.where(mask.any(axis=(0, 2)))[0]
    assert len(xls) == 4
    assert xls.min() >= 1
    assert xls.max() <= 10


def test_baseline_arrays_and_uncertainty() -> None:
    observed = np.arange(1 * 5 * 2, dtype=np.float32).reshape(1, 5, 2)
    mask = np.zeros_like(observed, dtype=bool)
    mask[:, 2, :] = True
    observed[:, 2, :] = np.nan
    linear, abstentions = linear_interpolate_array(observed, mask)
    assert abstentions == 0
    assert np.allclose(linear[:, 2, :], np.array([[[4.0, 5.0]]], dtype=np.float32))
    nearest = nearest_interpolate_array(observed, mask)
    assert np.array_equal(nearest[:, 2, :], observed[:, 1, :])
    with pytest.raises(UnsupportedUncertaintyError):
        LinearInterpolator(uncertainty=True)
    with pytest.raises(NotImplementedError):
        PocsInterpolator().fit("observed", "mask")


def test_metrics_perfect_and_controlled_errors() -> None:
    reference = np.ones((4, 4, 32), dtype=np.float32)
    for t in range(32):
        reference[:, :, t] += np.float32(np.sin(t / 3))
    prediction = reference.copy()
    mask = np.zeros(reference.shape, dtype=bool)
    mask[:, 1:3, :] = True
    assert masked_mae(reference, prediction, mask) == 0
    assert masked_rmse(reference, prediction, mask) == 0
    assert masked_nrmse(reference, prediction, mask) == 0
    assert masked_pearson(reference, prediction, mask) == pytest.approx(1)
    assert spectral_correlation(reference, prediction, mask, sample_interval_s=0.004)[
        "value"
    ] == pytest.approx(1)
    assert slice_wise_ssim(reference, prediction, mask)["value"] == pytest.approx(1)
    with pytest.raises(MetricError):
        masked_mae(reference, prediction, np.zeros_like(mask))
    with pytest.raises(MetricError):
        masked_mae(reference, np.full_like(reference, np.nan), mask)
