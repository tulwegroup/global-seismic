# Track 1 - Viridien Engagement Pack

Status: draft only - do not send without explicit authorization

Prepared: 2026-08-07

## Engagement Objective

Request access to one suitable post-stack migrated 3D volume, preferably
Viridien Zambezi Delta Offshore 3D or an equivalent lower-exposure dataset, for
independently custodied blind reconstruction validation.

The preferred arrangement is that Viridien retains custody or approves a neutral
custodian. The development team submits a frozen Docker container and receives
only approved results.

## Positioning

This is not a request for development data.

The dataset would be used solely as a blind validation instrument for a bounded
post-stack 3D seismic reconstruction task. No training, tuning, preprocessing
design or model optimization would occur on Viridien data.

## Draft Outreach

Subject: Information request for independently custodied blind seismic validation

Dear Viridien Data Library Team,

We are preparing an independent validation protocol for a bounded post-stack 3D
seismic reconstruction system. We are interested in whether Viridien could
support a sealed blind evaluation using Zambezi Delta Offshore 3D or another
suitable lower-exposure 3D volume from your library.

We are not requesting data transfer at this stage and will not download,
inspect or process any seismic data unless a formal rights and custody
arrangement is approved.

The preferred validation architecture is:

1. Viridien retains custody of the seismic data, or approves a neutral
   independent custodian.
2. The development team receives only a limited technical input/output contract.
3. The development team submits a frozen Docker container and model artifact.
4. The custodian runs the container in a network-disabled environment against
   the private seismic volume and sealed masks.
5. The custodian computes metrics independently.
6. Only approved aggregate metrics, run logs and agreed summaries are returned.

The seismic data would not enter the development environment. No training would
take place on the Viridien dataset.

Could you advise whether Viridien would consider such an arrangement and, if
so, what information, NDA, license or data-processing agreement would be needed
to evaluate feasibility?

Specific questions are attached below for convenience.

Regards,

[Authorized sender]

## Required Questions

Scientific and technical:

1. Is Zambezi Delta Offshore 3D, or an equivalent lower-exposure survey,
   available as a post-stack migrated amplitude volume?
2. Is the product time-domain, depth-domain or both?
3. What delivery formats are available for custodian evaluation?
4. Can geometry, sample interval, bin spacing, CRS and processing-level metadata
   be disclosed to a custodian?
5. Can a limited non-sensitive metadata contract be disclosed to developers?

Rights and confidentiality:

1. Can the dataset be used for internal blind validation?
2. Can Viridien retain custody and run the evaluation?
3. Can a neutral custodian run the evaluation under Viridien-approved terms?
4. Can aggregate benchmark metrics be retained and reported?
5. Can limited qualitative results or imagery be published if separately
   approved?
6. Can the development team remain blind to the data?
7. Is an NDA, research license or commercial license required?
8. Are model predictions or derived metrics owned by Viridien?
9. Must predictions, logs or containers be deleted after evaluation?
10. Can model weights leave the evaluation environment?

Operational:

1. Would Viridien support containerized execution?
2. Are network-disabled runs acceptable?
3. Are there jurisdiction restrictions on where evaluation may occur?
4. What is the expected timeline for feasibility review?
5. What commercial terms or fees should be expected?

## Viridien Track Exit Criteria

Proceed to V2 selection consideration only if:

- A suitable post-stack migrated product is confirmed.
- Rights support sealed evaluation.
- Custody model is accepted.
- Aggregate metric reporting is allowed or negotiable.
- Independence remains E0/E1 or equivalent.
- Cost and timing are acceptable.

