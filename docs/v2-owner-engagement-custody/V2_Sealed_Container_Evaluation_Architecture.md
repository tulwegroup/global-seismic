# V2 Sealed Container Evaluation Architecture

Status: draft

Prepared: 2026-08-07

## Architecture

```text
Development Team
        |
        | frozen model artifact
        | frozen Docker/OCI container
        | checksums
        v
Owner or Independent Custodian
        |
        | private V2 seismic volume
        | sealed masks
        | approved metric code
        v
Network-disabled execution
        |
        | read-only input mount
        | controlled output mount
        v
Custodian metric computation
        |
        +--> aggregate metrics
        +--> approved logs
        +--> failure categories
        +--> deviation report
        v
Project receives approved outputs only
```

## Container Requirements

The submitted container must:

- Run without network access
- Use declared input and output paths
- Write no data outside the output mount
- Avoid interactive prompts
- Emit a deterministic manifest of outputs
- Record model artifact checksum
- Record container digest
- Fail closed on missing required inputs
- Avoid telemetry or external calls

## Custodian Environment Requirements

The custodian environment must provide:

- Read-only input mount
- Controlled writable output mount
- Network disabled
- Resource limits
- Clock and environment recording
- Container digest verification
- Output manifest verification
- Independent metric computation

## Evaluation Inputs

Private:

- V2 seismic data
- Evaluation masks
- Hidden references
- Exact shape, coordinates and local statistics if sensitive

Permitted to developers:

- Input/output schema
- Approximate shape class
- Data dtype
- Axis order
- Missing-value encoding
- Required output dtype and dimensions

## Evaluation Outputs

Returned to project by default:

- Aggregate metrics
- Resource usage
- Container checksum
- Model artifact checksum
- Failure counts
- Protocol deviations

Not returned by default:

- Seismic images
- Reconstructed slices
- Hidden reference traces
- Exact masks
- Coordinates
- Headers
- Local statistics

