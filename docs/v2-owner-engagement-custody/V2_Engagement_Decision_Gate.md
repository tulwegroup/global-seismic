# V2 Engagement Decision Gate

Status: draft

Prepared: 2026-08-07

This gate determines whether candidate engagement evidence is strong enough to
produce a V2 Dataset Selection Decision Record v1.0.

## Gate V2-S - Scientific Suitability

Pass only if:

- 3D seismic is confirmed.
- Post-stack migrated amplitude volume is confirmed.
- Geometry is recoverable.
- Size is adequate for multiple contiguous missing-gap tests.
- Processing level is suitable for bounded reconstruction.
- The candidate differs materially from F3 in at least four dimensions.

Fail if:

- Only 2D, raw gathers or image previews are available.
- The product requires a fundamentally different scientific task.
- The volume is too small or too corrupted for meaningful evaluation.

## Gate V2-I - Independence

Pass only if:

- Candidate is not F3 or derived from F3.
- Development team has not accessed the data.
- Dataset has no known material use in the selected model's training.
- Exposure class is E0 or E1 for primary V2.
- E2 is accepted only as a fallback with written rationale.

Fail if:

- Dataset is a standard public ML benchmark.
- Candidate has been used for model tuning or architecture selection.
- Exposure cannot be managed.

## Gate V2-R - Rights

Pass only if:

- License or owner authorization supports sealed evaluation.
- Custodian processing is allowed.
- Predictions, logs and aggregate metrics may be retained.
- Aggregate result reporting is allowed or explicitly negotiated.
- NDA and confidentiality terms do not compromise scientific audit.

Fail if:

- Rights are incompatible or unresolved.
- Owner prohibits metrics retention.
- Owner prohibits independent audit.

## Gate V2-C - Custody

Pass only if:

- Owner-retained, neutral or project-independent custody is feasible.
- Development team can remain blind.
- Sealed masks can be protected.
- Custodian can run or administer the evaluation.

Fail if:

- Developers must receive the dataset.
- Custodian cannot prevent leakage.
- Owner requires uncontrolled access.

## Gate V2-O - Operational Feasibility

Pass only if:

- Data format can be handled under the protocol.
- Storage and compute needs are feasible.
- Timeline is acceptable.
- Cost is acceptable or approved.
- Container execution is practical.

Fail if:

- Processing jurisdiction, format, cost or infrastructure blocks the evaluation.

## Decision Outcomes

Allowed:

- Primary candidate selected for V2 authorization drafting
- Primary plus reserve selected
- Shortlist remains open
- No V2 dataset selected

Not allowed:

- Selection without rights evidence
- Selection by convenience
- Selection of E3/E4 as primary
- Dataset access before authorization

