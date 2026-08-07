# AOI-Inspired Synthetic Scenarios

Status: synthetic-only Phase 0 extension

## Purpose

AOI-inspired synthetic scenarios provide deterministic 3D seismic-like volumes
for testing workflow mechanics against different abstract geological styles.
They do not use, approximate, inspect or derive from real seismic data.

## What Is Supported

The base generator still supports:

- Flat reflectors
- Dipping reflector
- Fault throw
- Channel attenuation
- Gaussian noise

The optional `scenario` block adds:

- Fold deformation
- Salt-like body attenuation and rim uplift
- Stratigraphic wedge amplitude
- Localized noise scaling
- Descriptive AOI labels

Example:

```bash
uv run mvp01 scenario list
uv run mvp01 scenario explain synthetic-s1
uv run mvp01 scenario generate synthetic-s1
```

## AOI Boundary

An AOI scenario may use public, non-controlled, high-level descriptors such as
"passive-margin analogue" or "fold-and-thrust analogue". It must not:

- Use real seismic traces
- Use F3
- Use controlled headers, slices, interpretations or statistics
- Claim real coordinates
- Claim geological prediction capability
- Claim validation on field seismic

All synthetic AOI artifacts remain unrestricted D4 synthetic artifacts with
`LOCAL_SYNTHETIC_CARTESIAN` coordinates.

## Scenario Families

The initial registry contains six synthetic families:

- `synthetic-r1`: simple rift basin
- `synthetic-r2`: mature faulted rift
- `synthetic-pm1`: passive margin analogue
- `synthetic-ft1`: fold-thrust analogue
- `synthetic-s1`: salt-influenced basin
- `synthetic-c1`: channelized clastic system

## Testing Workflow

Run:

```bash
uv run mvp01 synthetic generate --config configs/synthetic_aoi_scenario.yaml
uv run mvp01 artifact verify synthetic-aoi-reference-v1
uv run mvp01 benchmark create-mask --reference-artifact synthetic-aoi-reference-v1 --config configs/gap_masks_aoi.yaml
uv run mvp01 benchmark apply-mask --reference-artifact synthetic-aoi-reference-v1 --mask-artifact synthetic-aoi-gap-mask-wide-v1
uv run mvp01 baseline run --method linear --observed-artifact synthetic-aoi-observed-wide-v1 --mask-artifact synthetic-aoi-gap-mask-wide-v1
uv run mvp01 metrics evaluate --reference-artifact synthetic-aoi-reference-v1 --prediction-artifact synthetic-aoi-linear-prediction-wide-v1 --mask-artifact synthetic-aoi-gap-mask-wide-v1
uv run mvp01 provenance verify
```
