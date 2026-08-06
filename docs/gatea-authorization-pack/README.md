# MVP-01 Gate-A Authorization Pack

This pack is for preparing the real Gate-A authorization record before any
controlled F3 intake. It is not an approval by itself.

Do not place completed approval records, signed PDFs, rights emails, F3 URLs,
download artifacts or controlled evidence inside this repository. Completed
records belong under the external custodian-controlled `GATEA_ROOT`.

## Pack Contents

- `gate_a_approval.template.yaml`: machine-readable approval template
- `rights_reviewer_assessment.md`: Legal/Rights Reviewer assessment template
- `data_custodian_declaration.md`: custodian responsibilities and attestation
- `project_lead_signoff.md`: project lead authorization template
- `evidence_manifest.template.tsv`: checksum manifest template
- `gate_a_execution_checklist.md`: pre-execution and execution checklist
- `gate_b_readiness_review.md`: post-Gate-A review template

## Required Sequence

1. Archive the original dGB clarification email and PDF under `GATEA_ROOT`.
2. Capture project page, license page and download pathway evidence.
3. Compute SHA-256 checksums for every evidence file.
4. Complete the Legal/Rights Reviewer assessment.
5. Complete the Data Custodian declaration.
6. Complete the Project Lead signoff.
7. Populate `GATEA_ROOT/approval/gate_a_approval.yaml`.
8. Validate with `mvp01 gatea verify-approval`.
9. Execute custodian-only intake only after validation passes.

Gate B remains unapproved throughout Gate A.
