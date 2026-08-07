# MVP-01 Phase 0

MVP-01 Phase 0 is a rights-independent, fail-closed engineering scaffold for
synthetic seismic reconstruction research. It validates governance, artifact
controls, provenance, deterministic synthetic volumes, simple baselines and
defined numerical metrics only.

It does not access, inspect, download, convert, preprocess, partition, train on
or publish F3 data. F3 CLI commands exist only to prove gate enforcement.

## Setup

```bash
uv sync --frozen --all-extras
```

The project is packaged as `mvp01` and exposes a Typer CLI:

```bash
uv run mvp01 project status
uv run mvp01 synthetic generate --config configs/synthetic_dataset.yaml
uv run mvp01 synthetic generate --config configs/synthetic_aoi_scenario.yaml
uv run mvp01 scenario list
uv run mvp01 scenario explain synthetic-s1
uv run mvp01 scenario generate synthetic-s1
uv run mvp01 aurora run --request docs/chat-demo/requests/list_scenarios.json
uv run mvp01 aurora chat --host 127.0.0.1 --port 8765
uv run mvp01 benchmark create-mask --reference-artifact synthetic-aoi-reference-v1 --config configs/gap_masks_aoi.yaml
uv run mvp01 benchmark create-mask --reference-artifact synthetic-reference-v1 --config configs/gap_masks.yaml
uv run mvp01 benchmark apply-mask --reference-artifact synthetic-reference-v1 --mask-artifact synthetic-gap-mask-narrow-v1
uv run mvp01 baseline run --method linear --observed-artifact synthetic-observed-narrow-v1 --mask-artifact synthetic-gap-mask-narrow-v1
uv run mvp01 metrics evaluate --reference-artifact synthetic-reference-v1 --prediction-artifact synthetic-linear-prediction-narrow-v1 --mask-artifact synthetic-gap-mask-narrow-v1
uv run mvp01 provenance verify
```

## Gates

Gate state is read from `configs/project_state.yaml`. Application code can read
and validate this file, but cannot approve gates or create approval records.
Both gates are unapproved by default. Gate B can never validate unless Gate A is
approved and valid.

## Testing

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src --strict
uv run pytest --cov=src/mvp01 --cov-report=term-missing
```

## Limitations

Phase 0 validates only software governance, reproducibility, synthetic-data
handling, provenance, artifact controls, basic interpolation mechanics and
defined numerical metrics. It does not validate reconstruction performance on
field seismic data or any geological interpretation capability.

## AOI-Inspired Synthetic Scenarios

`configs/synthetic_aoi_scenario.yaml` demonstrates a synthetic-only AOI
analogue. It adds optional scenario controls for fold deformation, salt-like
attenuation, stratigraphic wedge amplitude and localized noise scaling.

These scenarios use `LOCAL_SYNTHETIC_CARTESIAN` coordinates and must not claim a
real-world EPSG reference or derive from controlled seismic data. They are for
software, workflow and benchmark-mechanics testing only.

## Aurora Chat Experience

`mvp01 aurora chat` starts a local synthetic-only conversation shell over the
deterministic command layer. It can guide scenario generation, truth-overlay
rendering, gap creation, simple baseline reconstruction, metric comparison,
provenance checks and F3 refusal explanations. It does not access real seismic
data or change gate status.
