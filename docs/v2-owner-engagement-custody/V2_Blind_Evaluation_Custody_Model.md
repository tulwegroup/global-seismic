# V2 Blind Evaluation Custody Model

Status: draft

Prepared: 2026-08-07

## Custody Objective

The V2 dataset must remain independent from model development. The development
team should not possess or inspect the raw seismic volume, converted data,
hidden regions, masks, local statistics, headers or slices.

## Preferred Custody Options

### Option A - Owner-Retained Custody

The owner retains the data and runs the sealed evaluation.

Best for:

- Commercial owner such as Viridien
- Maximum confidentiality
- Strongest independence

Risks:

- Owner must support container execution
- Metric computation must be transparent enough for audit
- Turnaround may be slower

### Option B - Neutral Independent Custodian

An agreed independent geophysical consultancy, university group or testing
institution holds the data under owner-approved terms.

Best for:

- Commercial data when owner cannot run containers
- Public data requiring clean-room administration
- Repeatable independent audit

Risks:

- Requires data-processing agreement
- Requires custodian competence and secure infrastructure

### Option C - Project Custodian Separate From Developers

A named project custodian holds the data outside Git and outside the development
environment.

Best for:

- Public fallback candidates
- BOEM/USGS or Poseidon if terms allow

Risks:

- Weaker independence than owner-retained custody
- Requires strict separation from developers

## Custodian Responsibilities

The custodian must:

- Archive source evidence and terms
- Preserve source checksums
- Maintain controlled storage
- Convert data only under approved protocol
- Generate sealed masks
- Run evaluation containers
- Prevent network access during execution
- Compute metrics independently
- Return only approved outputs
- Preserve audit logs
- Record deviations

## Developer Restrictions

Developers may receive:

- Input/output contract
- Shape range
- Axis conventions
- Dtype requirements
- Missing-value encoding
- Approved aggregate results after execution

Developers must not receive:

- Dataset files
- Converted Zarr or SEG-Y
- Slices or previews
- Headers
- Exact masks
- Exact hidden coordinates
- Amplitude histograms or local statistics
- Frequency spectra

## Returned Outputs

Allowed by default:

- Aggregate metrics
- Container checksum
- Model artifact checksum
- Runtime logs with sensitive paths redacted
- Failure categories
- Protocol deviation log

Requires explicit written approval:

- Images
- Slices
- Reconstructed seismic panels
- Exact coordinates
- Header extracts
- Local statistics

