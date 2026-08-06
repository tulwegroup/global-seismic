# V2 Rights Due Diligence Checklist

Status: draft

Prepared: 2026-08-07

This checklist must be completed before any V2 data access, download,
custodian transfer or sealed evaluation.

## Evidence to Archive

- Current license text
- Current terms of use
- Dataset owner statement
- Repository access terms
- Source page screenshot or PDF print
- Download pathway description
- Any attribution requirements
- Any restrictions on commercial reference
- Contact notes or written clarification, if authorized contact occurs
- SHA-256 manifest for all evidence artifacts

## Rights Questions

For each question record:

```text
EXPLICITLY ALLOWED
NEGOTIABLE
UNCLEAR
PROHIBITED
```

Questions:

1. Can the custodian hold the data?
2. Can a sealed model container run against the data?
3. Can outputs be retained?
4. Can aggregate metrics be published?
5. Can limited images be published?
6. Can the development team remain blind to the data?
7. Can the custodian disclose survey metadata?
8. Can the result be independently audited?
9. Must the data be deleted after evaluation?
10. Are there geographic processing restrictions?
11. Must processing occur on owner infrastructure?
12. Are derived predictions owned by the data owner?
13. Can benchmark results be commercially referenced?
14. Can the experiment be repeated?
15. Is an NDA required?
16. Is a license fee required?
17. Are model weights permitted to leave the evaluation environment?
18. Is model memorization testing required?

## Rights Suitability Decision

Assign one:

- R0: clear and compatible
- R1: compatible subject to standard agreement
- R2: material ambiguity
- R3: significant restrictions
- R4: incompatible

R4 disqualifies the candidate.

R2 requires owner clarification before authorization.

## Required Sign-Off

The Rights Reviewer must explicitly state whether the evidence supports:

- Evaluation workflow
- Custodian model
- Sealed container execution
- Result retention
- Aggregate reporting
- Any publication plan

The Project Lead must separately approve candidate selection. Selection is not
authorization to access the data.

