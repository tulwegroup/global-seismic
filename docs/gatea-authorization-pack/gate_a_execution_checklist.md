# Gate-A Execution Checklist

## Before Approval

- [ ] `phase0-v1.0` and `gate-a-tooling-v1.0` tags are recorded.
- [ ] Original rights clarification email is archived externally.
- [ ] Rights clarification PDF is archived externally.
- [ ] Project page snapshot is archived externally.
- [ ] License snapshot is archived externally.
- [ ] Download pathway evidence is archived externally.
- [ ] SHA-256 checksums are computed for all evidence.
- [ ] Legal/Rights Reviewer assessment is complete.
- [ ] Data Custodian declaration is complete.
- [ ] Project Lead signoff is complete.
- [ ] Signed Gate-A authorization PDF is archived externally.
- [ ] `GATEA_ROOT/approval/gate_a_approval.yaml` is populated.

## Approval Validation

- [ ] `GATEA_ROOT` is absolute and outside the repository.
- [ ] `GATEA_ROOT` is not world-writable.
- [ ] Gate A approval YAML validates.
- [ ] Operator ID matches approved Data Custodian.
- [ ] Evidence files exist.
- [ ] Evidence checksums match.
- [ ] Approved URL and host match exactly.
- [ ] Authorized operations are limited to Gate A.
- [ ] Gate B remains false.

Command:

```bash
uv run mvp01 gatea verify-approval
```

## Controlled Intake

- [ ] Run `uv run mvp01 gatea download`.
- [ ] Confirm source archive is immutable.
- [ ] Confirm download record and headers are captured.
- [ ] Run safe quarantine extraction.
- [ ] Generate source package manifest.
- [ ] Complete package classification.
- [ ] Prepare clean candidate.
- [ ] Register CBVS inspection record.
- [ ] Register SEG-Y export record.
- [ ] Inspect SEG-Y audit artifact.
- [ ] Convert SEG-Y to Zarr.
- [ ] Validate exact numerical and geometry integrity.
- [ ] Run clean-room verification.
- [ ] Build evidence bundle.
- [ ] Generate Gate-A close-out report.

## Prohibited Throughout

- [ ] No model training.
- [ ] No baseline fitting.
- [ ] No preprocessing or normalization.
- [ ] No partitioning.
- [ ] No developer release.
- [ ] No Gate B approval.
