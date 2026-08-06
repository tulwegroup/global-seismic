# MVP-01 V2 Owner Engagement and Data Custody Master Pack

Status: draft for review and authorization

Prepared: 2026-08-07

## Purpose

This pack prepares controlled engagement with candidate V2 dataset owners and
custodians. The immediate objective is to determine whether at least one
candidate can pass:

```text
V2-S Scientific suitability         PASS
V2-I Independence                   PASS
V2-R Rights                         PASS
V2-C Custody                        PASS
V2-O Operational feasibility        PASS
```

Only after those gates pass may the programme issue a V2 Dataset Selection
Decision Record v1.0 and draft the independent V2 validation protocol.

## Current Candidate Hierarchy

| Track | Candidate | Role | Status |
| --- | --- | --- | --- |
| 1 | Viridien Zambezi Delta Offshore 3D or equivalent lower-exposure Viridien volume | Priority controlled/private engagement | Not contacted |
| 2 | BOEM/USGS NAMSS Beaufort Sea 3D | Public-government fallback | Not contacted |
| 3 | Poseidon 3D | Public open-data fallback | Not contacted |

No candidate is selected or authorized.

## Engagement Principles

The V2 dataset is a blind validation instrument, not a development dataset.

Owner engagement must make clear that:

- The development team does not need possession of the seismic data.
- The owner or an agreed independent custodian may retain custody.
- The project can submit a frozen Docker container for evaluation.
- The custodian can execute the container in a controlled environment.
- Only approved metrics, logs and summaries need be returned.
- No model training occurs on the V2 candidate.
- No seismic data enters the development environment.
- Publication scope can be negotiated before access.
- NDA, confidentiality and data-processing restrictions are acceptable if they
  preserve scientific auditability.

## Engagement Tracks

### Track 1 - Viridien

Goal:

Request a suitable post-stack migrated 3D seismic volume, preferably Zambezi
Delta Offshore 3D or an equivalent lower-exposure survey, for independently
custodied blind reconstruction validation.

Decision target:

Determine whether Viridien can support an E0/E1-style controlled V2 benchmark
with owner-retained or neutral-custodian execution.

### Track 2 - BOEM/USGS

Goal:

Determine whether a specific Beaufort Sea 3D product exists that is post-stack,
migrated, large enough and legally usable for blind validation while remaining
with a custodian.

Decision target:

Determine whether the public-government dataset can function as a lower-exposure
public fallback despite public availability.

### Track 3 - Poseidon 3D

Goal:

Resolve rights, exposure and custody questions for Poseidon 3D, especially
whether a sealed evaluation can remain meaningful despite public open-data
availability.

Decision target:

Determine whether Poseidon should remain a public fallback, become a protocol
rehearsal dataset only or be rejected for V2 independence.

## Required Evidence Before Selection

Before Primary V2 selection, preserve:

- Owner or repository response
- Current license and terms
- Custodian feasibility statement
- Permitted publication scope
- Data retention and deletion rules
- Processing-jurisdiction rules
- Confirmation of post-stack migrated product
- Product format and metadata summary
- Exposure and contamination update
- Development-team no-exposure declaration
- Pretrained-model provenance declaration

## Non-Authorization Statement

This pack is not authorization to access any candidate dataset. It is a
controlled preparation package for future owner engagement.

Gate A remains unchanged. Gate B remains false.

