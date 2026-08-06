# V2 Exposure and Contamination Audit

Status: draft

Prepared: 2026-08-07

## Method

For serious candidates, searches used combinations of:

```text
"<survey name>" machine learning
"<survey name>" deep learning
"<survey name>" seismic interpolation
"<survey name>" seismic reconstruction
"<survey name>" seismic denoising
"<survey name>" neural network
"<survey name>" dataset
"<survey name>" github
"<survey name>" kaggle
"<survey name>" huggingface
"<survey name>" zenodo
"<survey name>" arxiv
"<survey name>" SEG
```

Absence of hits is not proof of no exposure. The audit language is limited to
known exposure identified in searches performed as of 2026-08-07.

## Candidate Exposure Findings

### V2-001 TGS Roosevelt 3D

Exposure class: E1.

Known exposure:

- No material public ML benchmark exposure identified in searches performed as
  of 2026-08-07.

Risk:

- Commercial survey metadata is public.
- Full training-data provenance of any external pretrained model may remain
  opaque.

Decision:

- Future candidate only until final processed data is available.

### V2-002 TGS Utica 3D Merge

Exposure class: E1.

Known exposure:

- No material public ML benchmark exposure identified in searches performed as
  of 2026-08-07.

Risk:

- Commercial metadata is public.
- Owner confirmation is required to establish data secrecy and custodian
  controls.

Decision:

- Strong controlled alternate.

### V2-003 SLB North Taranaki MC3D

Exposure class: E1.

Known exposure:

- No material public ML benchmark exposure identified in searches performed as
  of 2026-08-07.

Risk:

- Commercial data-library page is public.
- Survey may have industry exposure through licensed users.

Decision:

- Strong alternate if SLB can support blind sealed evaluation.

### V2-004 Viridien Zambezi Delta Offshore 3D

Exposure class: E1.

Known exposure:

- No material public ML benchmark exposure identified in searches performed as
  of 2026-08-07.

Risk:

- Commercial survey may have licensed-user exposure.
- Exact product and sealed-evaluation terms require owner confirmation.

Decision:

- Top owner-engagement target if Viridien can support sealed evaluation.

### V2-005 BOEM / USGS NAMSS Beaufort Sea

Exposure class: E2.

Known exposure:

- No material public ML benchmark exposure identified in searches performed as
  of 2026-08-07.

Risk:

- Public-domain data may be downloadable by others.
- Survey-level products could become publicly indexed.

Decision:

- Strong public fallback if a post-stack migrated product is confirmed.

### V2-006 Poseidon 3D

Exposure class: E2.

Known exposure:

- Public open-data listing exists.
- TerraNubis public project listing exists.
- No evidence found in current searches that Poseidon is as standard a seismic
  ML benchmark as F3, Parihaka or Penobscot.

Risk:

- Public availability means web-scale exposure cannot be excluded.
- Public slices, notebooks or derived examples may exist now or later.

Decision:

- Strong operational fallback, not strongest independence candidate.

### V2-007 Utah FORGE 3D Seismic

Exposure class: E2.

Known exposure:

- Public research repository listing exists.
- Geophysical research exposure is expected.
- No material seismic ML benchmark exposure identified in searches performed as
  of 2026-08-07.

Risk:

- Scientific setting may be less comparable to F3 reconstruction if hard-rock
  geothermal seismic has materially different signal characteristics.

Decision:

- Investigate if post-stack migrated product is compatible.

### V2-008 UK NDR 3D Post-Stack Package

Exposure class: E2/E3.

Known exposure:

- UK NDR post-stack package exists.
- OpenSeisML and other seismic ML initiatives create possible overlap risk for
  UK NDR data.

Risk:

- A specific survey must be selected and checked against ML repositories and
  publications.

Decision:

- Do not select until survey-specific exposure is cleared.

### V2-009 Equinor Volve

Exposure class: E3.

Known exposure:

- Public Volve Data Village has broad research and tutorial visibility.

Risk:

- North Sea region reduces contrast from F3.
- Dataset may be used in many demonstrations or derived examples.

Decision:

- Supplementary validation only, not primary V2.

### V2-010 Kahu 3D

Exposure class: E2/E3.

Known exposure:

- SEG Wiki public description exists.
- Less obvious ML benchmark exposure than Parihaka from current searches.

Risk:

- Public dataset; current official source and exposure depth need confirmation.

Decision:

- Possible fallback after official NZPAM source and exposure confirmation.

### V2-011 Parihaka 3D

Exposure class: E4.

Known exposure:

- Public benchmark-style use is significant in seismic ML literature and
  examples.

Risk:

- Not independent enough for primary V2.

Decision:

- Disqualified as primary independent V2.

### V2-012 Penobscot 3D

Exposure class: E4.

Known exposure:

- Public benchmark-style use is significant in seismic ML literature and
  examples.

Risk:

- Standard public seismic benchmark behavior; likely exposure to model
  development ecosystem.

Decision:

- Disqualified as primary independent V2.

## Required Future Declarations

Before final selection, obtain signed declarations from:

- Development team
- V2 custodian
- Model owner/provider if external pretrained components are used

Declarations must cover prior dataset access, model training provenance,
benchmark use, uncertainty in provenance and any suspected overlap.
