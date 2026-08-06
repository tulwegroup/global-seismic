# MVP-01 V2 Owner Engagement Authorization and Execution Record

Status: draft for sign-off before any owner contact

Prepared: 2026-08-07

Engagement-pack baseline: `a2b1790`

## Purpose

This record authorizes, once signed, controlled communication with named
candidate dataset owners or custodians for the sole purpose of determining
whether a candidate can support Independent V2 blind validation.

This record does not authorize:

- Dataset access
- Dataset download
- License acceptance
- NDA acceptance
- Payment
- Account creation
- Data transfer
- Seismic inspection
- V2 dataset selection
- F3 access
- Gate A changes
- Gate B changes
- Model training or tuning

## Authorized Engagement Scope

Permitted communication:

- Ask whether a suitable post-stack migrated 3D volume exists.
- Ask whether owner-retained or neutral-custodian sealed evaluation is possible.
- Ask what license, NDA, data-processing or publication constraints would apply.
- Ask whether aggregate metrics, logs and approved summaries may be retained or
  reported.
- Ask whether a frozen Docker or OCI container can be executed in a controlled
  environment.
- Ask whether the development team can remain blind to the seismic data.
- Ask for non-sensitive metadata sufficient to assess scientific and operational
  feasibility.

Prohibited communication:

- Do not request immediate data delivery.
- Do not ask for credentials.
- Do not accept portal terms.
- Do not accept license terms.
- Do not accept an NDA.
- Do not commit to payment.
- Do not promise publication.
- Do not promise commercial reference.
- Do not state that any candidate is selected.
- Do not claim that any candidate is unseen.
- Do not disclose F3-controlled details.
- Do not provide model weights, containers or private project artifacts unless
  separately authorized.

## Authorized Organizations

Primary track:

- Viridien, for Zambezi Delta Offshore 3D or an equivalent lower-exposure
  Viridien-controlled 3D post-stack migrated volume.

Fallback tracks:

- BOEM and/or USGS NAMSS, for a specific Beaufort Sea 3D post-stack migrated
  public-government product.
- Poseidon 3D authoritative custodian or owner, including TGS Open Data or the
  current rights custodian, for rights and sealed-evaluation clarification.

No other owner or repository is authorized by this record.

## Authorized Sender

Authorized sender:

```text
TO BE COMPLETED BY PROJECT LEAD
```

Backup sender:

```text
TO BE COMPLETED BY PROJECT LEAD
```

No outreach may be sent until the sender is named and this record is signed.

## Required Approvals Before First Contact

Project Lead:

- Name:
- Signature:
- Date:

Rights Reviewer:

- Name:
- Signature:
- Date:

Data Custody Lead:

- Name:
- Signature:
- Date:

Communications owner, if required:

- Name:
- Signature:
- Date:

## Approved Outreach Materials

Baseline materials from `a2b1790`:

- `Track_1_Viridien_Engagement_Pack.md`
- `Track_2_BOEM_USGS_Beaufort_Engagement_Pack.md`
- `Track_3_Poseidon_Engagement_Pack.md`
- `V2_Information_Request_Form.md`
- `V2_Blind_Evaluation_Custody_Model.md`
- `V2_Sealed_Container_Evaluation_Architecture.md`
- `V2_Rights_and_NDA_Terms_Sheet.md`

Any substantive change to the outreach text must be versioned and re-approved
before use.

## Engagement Execution Order

1. Viridien
2. BOEM/USGS Beaufort Sea
3. Poseidon 3D

The fallback tracks may proceed in parallel only if the Project Lead explicitly
approves parallel engagement.

Parallel fallback approval:

```text
YES / NO - TO BE COMPLETED
```

## Evidence Register Requirement

Every sent message and received response must be recorded in the V2 engagement
evidence register. Each response must be mapped to:

- V2-S: scientific suitability
- V2-I: independence
- V2-R: rights
- V2-C: custody
- V2-O: operational feasibility

All evidence must be stored outside Git if it contains private correspondence,
confidential terms, signed records or owner-identifying sensitive material.

## Stop Conditions

Stop and escalate before taking further action if an owner or custodian:

- Provides a direct data-download link.
- Requests license or NDA acceptance.
- Requests account creation.
- Requests payment commitment.
- Requires developer possession of the data.
- Prohibits aggregate metric retention.
- Prohibits independent audit.
- Claims ownership of model weights.
- Requires disclosure of F3-controlled information.
- Sends confidential material not covered by an approved handling process.

## Authorization Decision

Engagement authorized:

```text
YES / NO - TO BE COMPLETED
```

Authorized organizations:

```text
TO BE COMPLETED
```

Authorized sender:

```text
TO BE COMPLETED
```

Effective date:

```text
TO BE COMPLETED
```

Expiration or review date:

```text
TO BE COMPLETED
```

## Gate Status

```text
Gate A: unchanged
Gate B: false
F3 access: none
Independent V2 data access: none
Owners contacted by this record: none until signed and executed
```

