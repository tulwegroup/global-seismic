# MVP-01 Independent V2 Dataset Requirements v1.0

Status: frozen draft for review and sign-off

Prepared: 2026-08-07

## Purpose

The Independent V2 dataset validates only the bounded MVP-01 task:
reconstruction of spatially contiguous missing portions of a post-stack 3D
migrated seismic volume, with uncertainty and failure representation.

V2 does not validate hydrocarbon prediction, geological interpretation, well
prediction, frontier-basin prediction without seismic, multi-physics inversion
or drilling decisions.

## Non-Negotiable Scientific Requirement

The V2 dataset must test transfer beyond F3, not merely provide another hidden
patch from a familiar public benchmark.

The selected dataset must differ materially from F3 in at least four meaningful
dimensions, including at least:

- One geological dimension
- One acquisition or processing dimension
- One sampling or signal-character dimension

## Required Data Type

Required:

- Real field 3D seismic reflection data
- Post-stack migrated seismic amplitude volume
- Regular or recoverable inline/crossline geometry
- Trace or companion metadata adequate to reconstruct geometry
- Auditable source format, preferably SEG-Y or an owner-supported equivalent
- Convertible to an internal sealed-evaluation format such as Zarr

Preferred:

- Time-domain post-stack migration
- Final or near-final processing product
- Survey-level processing report or repository metadata

Excluded as primary V2:

- Synthetic-only data
- 2D-only data
- Raw shot records only
- Image previews without trace data
- Crops whose survey and rights provenance cannot be established
- Standard ML benchmark volumes with extensive public exposure

## Size and Sampling

The dataset must be large enough for multiple contiguous-missing-region tests
and statistically meaningful segment-level evaluation.

Preferred minimum:

- Approximately 400 by 400 traces after removing unusable edges
- At least 256 samples in the vertical axis for a usable sealed subvolume
- Preferred sealed subvolume at least 512 by 512 by 512 samples

Record but do not force F3-equivalent sampling:

- Inline spacing
- Crossline spacing
- Sample interval
- Number of samples
- Survey area
- Trace count

Differences from F3 sampling are scientifically useful if the bounded
reconstruction task remains comparable.

## Metadata Requirements

Required or strongly preferred:

- Inline/crossline mapping
- Coordinate reference system where applicable
- Time or depth origin
- Sample interval
- Processing level
- Survey vintage
- Basic acquisition and processing description
- Null and missing-trace conventions
- Scaling, clipping and amplitude-unit notes where available

Unknown metadata must remain:

```text
UNKNOWN - REQUIRES OWNER CONFIRMATION
```

## Data Quality Requirements

The selected dataset must contain enough real seismic complexity to evaluate:

- Reflector continuity
- Dipping events
- Faults or structural discontinuities where present
- Variable signal character
- Realistic noise
- Missing-data reconstruction

Avoid a volume that is so smoothed, interpolated or interpreted that
reconstruction becomes trivial.

## Independence Requirements

The selected dataset must be assigned an exposure class:

- E0: strongest independence; not public, custodian-held, no known ML benchmark
  history
- E1: controlled-access and low known exposure
- E2: public but low known ML exposure
- E3: significant public or ML exposure
- E4: standard benchmark; disqualified as primary V2

Primary V2 should be E0 or E1. E2 is a fallback only. E3/E4 cannot be the
primary independent V2 dataset.

Do not claim a public dataset has never been seen by any model. Use:

```text
No material public exposure identified in the searches performed as of
2026-08-07.
```

## Rights Requirements

The selected dataset must have documented rights for:

- Custodian possession or owner-hosted sealed evaluation
- Running a frozen model container against the data
- Internal conversion to the sealed benchmark format
- Retaining predictions, logs, metrics, manifests and checksums
- Publishing aggregate metrics if publication is intended
- Independent audit of the evaluation

Rights class:

- R0: clear and compatible
- R1: compatible subject to standard agreement
- R2: material ambiguity requiring owner clarification
- R3: significant restrictions
- R4: incompatible

R4 candidates are disqualified. R2 candidates cannot be authorized until owner
clarification resolves the ambiguity.

## Custody Requirements

The V2 dataset must be held by a custodian independent of model development.
Acceptable custodians include:

- Dataset owner
- Government repository
- University partner
- Independent geophysical consultancy
- Contracted neutral evaluator

The development team must not receive the raw volume, converted volume,
evaluation masks, hidden traces, slices, local statistics or headers unless a
later signed authorization permits release.

## Selection Threshold

A candidate may be recommended as Primary V2 only if:

- No hard disqualifier applies
- Total score is at least 80/100
- Scientific suitability is at least 18/25
- Independence is at least 20/25
- Rights feasibility is at least 15/20
- Custodian feasibility is at least 7/10
- Exposure class is E0 or E1
- V2-S, V2-I, V2-R, V2-C and V2-O gates all pass

Until rights and custodian terms are confirmed, the correct output is a
candidate for owner engagement, not an authorized V2 dataset.

