# V2 Rights and NDA Terms Sheet

Status: draft

Prepared: 2026-08-07

This sheet defines the terms that must be clarified before any V2 candidate can
be selected or accessed.

## Required Rights

The agreement must allow:

- Custodian possession or owner-hosted evaluation
- Running a frozen container against private seismic data
- Data conversion for internal evaluation, if needed
- Mask generation
- Prediction generation
- Metric computation
- Retention of predictions, logs, checksums and aggregate metrics
- Independent audit
- Development-team blindness to the dataset

## Publication Scope

Clarify whether each is allowed:

- Aggregate scalar metrics
- Segment-level metrics
- Runtime and resource-use summaries
- Failure category summaries
- Limited seismic images
- Reconstructed images
- Survey name disclosure
- Basin or country disclosure
- Commercial reference to results

## Confidentiality Terms

Acceptable:

- NDA
- Confidential survey identity
- No image publication
- Owner review of public statements
- Owner-retained custody
- Neutral evaluator requirement
- Data deletion after evaluation if metrics and audit logs may be retained

Potentially unacceptable:

- No retention of metrics
- No independent audit
- No container execution
- No disclosure of any aggregate results
- Owner ownership of model weights
- Prohibition on reporting benchmark outcome
- Requirement that developers inspect or handle data

## Derived Outputs

Clarify ownership and permitted handling of:

- Predictions
- Residuals
- Masks
- Metrics
- Logs
- Model weights
- Container image
- Runtime traces

## Rights Decision

Assign one:

- R0: clear and compatible
- R1: compatible subject to standard agreement
- R2: material ambiguity
- R3: significant restrictions
- R4: incompatible

R4 disqualifies the candidate. R2 blocks authorization until clarified.

