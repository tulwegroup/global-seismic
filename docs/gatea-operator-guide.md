# Gate-A Operator Guide

1. Create an external custodian-controlled `GATEA_ROOT`.
2. Place the signed Gate-A approval at `approval/gate_a_approval.yaml`.
3. Place all referenced rights evidence files under the controlled root.
4. Run `mvp01 gatea verify-approval`.
5. Only after approval validates, run `mvp01 gatea download`.
6. Extract only to quarantine with `mvp01 gatea extract-quarantine`.
7. Generate and review the package manifest.
8. Provide `approval/package_classification.yaml` covering every package file.
9. Prepare the clean candidate; unknown and prohibited files block this step.
10. Register custodian CBVS and SEG-Y evidence records.
11. Convert the SEG-Y audit artifact to Zarr and validate exact integrity.
12. Run clean-room verification, build evidence, and generate close-out report.

No model training, preprocessing, partitioning, baseline fitting or developer
release is allowed in Gate A.

Docker runtime verification is performed in CI using a synthetic external
`GATEA_ROOT` mount and false gate state.
