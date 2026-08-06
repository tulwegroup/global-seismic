# V2 Custodian and Sealed Evaluation Requirements v1.0

Status: frozen draft for review and sign-off

Prepared: 2026-08-07

## Custodian Principle

The independent V2 dataset must be held by an entity independent of model
development. The custodian must not participate in training, architecture
selection, hyperparameter tuning, preprocessing design or baseline fitting.

## Acceptable Custodians

Acceptable:

- Dataset owner
- Government repository acting as evaluator or data host
- University partner not involved in model development
- Independent geophysical consultancy
- Contracted neutral evaluation institution

Not acceptable:

- Model-development team
- Project contributor involved in training decisions
- Any party that has incentive to tune the model to the benchmark

## Data Held by Custodian

The custodian holds:

- Source data package
- Source checksums
- License and rights evidence
- Converted evaluation volume
- Evaluation masks
- Hidden reference traces
- Evaluation logs
- Prediction outputs
- Metric computation scripts and results
- Protocol deviations

## Developer Metadata Contract

Developers may receive only generic metadata needed for container compatibility:

- Data type: post-stack 3D seismic
- Time or depth axis class
- Shape range, not exact shape if secrecy is needed
- Sample interval range
- Bin-spacing range
- Input dtype
- Missing-value encoding
- Dimension order
- Required input and output paths
- Required output dtype and shape

Developers must not receive:

- Raw or converted data
- Slices
- Headers
- Exact coordinates
- Exact masks
- Exact hidden intervals
- Local statistics
- Amplitude histograms
- Frequency spectra

## Sealed Evaluation Architecture

```text
Development Team
        |
        | submits frozen container and model artifact checksums
        v
Independent Custodian Environment
        |
        | private V2 seismic data and sealed masks
        v
Network-disabled evaluation run
        |
        +--> predictions
        +--> run logs
        +--> container checksum
        +--> resource-use record
        v
Custodian metric computation
        |
        +--> aggregate metrics
        +--> approved non-image summaries
        +--> failure classifications
        +--> protocol deviations
        v
Development Team receives approved outputs only
```

## Required Execution Controls

- Network disabled during evaluation
- Read-only input mount
- Write-only or controlled output mount
- Fixed container digest
- Fixed model artifact checksums
- Fixed protocol version
- Sealed mask seed preserved by custodian
- No interactive debugging against private data
- No repeated submissions unless protocol permits them
- Custodian independently computes final metrics

## Returned Results

Allowed by default:

- Aggregate scalar metrics
- Segment-level metrics if they do not reveal hidden geometry
- Runtime logs with sensitive paths redacted
- Failure category counts
- Container digest and model artifact checksum
- Protocol deviations

Requires explicit Rights Reviewer and Project Lead approval:

- Seismic slices
- Reconstructed images
- Exact mask visualization
- Coordinates
- Header extracts
- Local statistics
- Geological interpretation products

