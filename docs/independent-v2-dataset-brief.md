# MVP-01 Independent V2 Dataset Requirements and Candidate Selection Brief v1.0

Status: draft for review and sign-off

Prepared: 2026-08-07

This brief defines the independent V2 benchmark workstream. It does not
authorize access to F3, change Gate A or Gate B, or permit model training on
controlled seismic data.

The V2 dataset must test transfer beyond F3, not simply provide another hidden
patch from a similar public benchmark.

## 1. Frozen V2 Dataset Requirements

### Scientific Purpose

V2 is the independent benchmark for bounded post-stack seismic reconstruction.
It must measure whether the eventual reconstruction system transfers beyond the
F3 design environment.

The selected dataset must differ materially from F3 in at least three of these
dimensions:

- Geological setting
- Geographic region
- Acquisition geometry
- Processing vintage or processing flow
- Frequency content
- Noise regime
- Structural style
- Depositional system
- Survey scale or sampling density

### Required Data Type

The selected dataset must contain a real field 3D seismic reflection volume:

- Post-stack migrated or post-stack time/depth migrated amplitude volume
- SEG-Y, MDIO, Zarr, or another auditable format convertible to Zarr
- Trace headers or companion metadata sufficient to reconstruct survey geometry
- No synthetic-only benchmark as the final V2 dataset
- No interpretation labels required for V2 selection
- Pre-stack data may exist, but V2 evaluation must use only the approved
  post-stack bounded-reconstruction volume unless a later gate authorizes more

### Minimum Technical Shape

The selected dataset must support at least one sealed evaluation volume with:

- Minimum usable subvolume: 256 inline by 256 crossline by 256 vertical samples
- Preferred usable subvolume: at least 512 by 512 by 512 samples
- Vertical sampling: 1 ms to 8 ms time sampling, or documented depth sampling
- Spatial sampling: documented inline and crossline spacing, preferably 6.25 m
  to 50 m bins
- Amplitude data: numeric, signed or floating point, with documented nulls,
  scaling and clipping rules
- Geometry: internally consistent inline, crossline, trace, coordinate and
  vertical-axis metadata
- Quality: sufficient signal continuity for reconstruction scoring after
  masking, with no pervasive corruption across the selected evaluation region

If a candidate fails the minimum usable subvolume, it may be retained only as a
secondary diagnostic dataset, not the V2 benchmark.

### Processing Level

The preferred processing level is final or near-final post-stack migrated data.
The selected product must be stable enough that V2 results are not dominated by
source processing defects.

Allowed:

- Final post-stack time migration
- Final post-stack depth migration
- Public or licensed reprocessed post-stack products
- Angle stacks only if a single stack is frozen as the benchmark input

Excluded for V2 benchmark selection:

- Raw shot gathers only
- Uncorrelated field records only
- Proprietary interpretation images without trace data
- Heavily derived ML labels without access to the underlying seismic volume
- Crops whose source survey and rights cannot be verified

### Rights Requirements

The selected dataset must have explicit rights for:

- Internal research and development use
- Custodian-held sealed evaluation
- Conversion to internal Zarr or equivalent benchmark format
- Generation and storage of derived masks, metrics and audit logs
- Reporting aggregate benchmark results
- Long-term retention of evidence, manifests and checksums

The selected dataset must not require:

- Redistribution of the seismic data
- Publication of seismic slices or derived images
- Developer access to the raw or converted data before the relevant gate
- Terms that conflict with clean-room evaluation

Public data is not automatically acceptable. Rights must be evidenced by a
current source page, license text, terms snapshot, data owner statement or signed
authorization.

### Definition of "Unseen"

"Unseen" means all of the following:

- The dataset is not F3 and is not a crop, derivative, reinterpretation, format
  conversion or repackaging of F3.
- No MVP-01 developer has accessed seismic samples, slices, volumes, statistics,
  masks, headers or derived arrays from the candidate before authorization.
- No training, preprocessing, normalization design, architecture selection or
  baseline fitting has used the candidate.
- No pretrained seismic model used by MVP-01 is known or suspected to have been
  trained on the candidate survey or a derivative of it.
- If a general-purpose pretrained model is used, its role and training exposure
  limits are documented. Since public web-scale exposure cannot be proven absent,
  a public dataset with known online slices, papers or tutorials carries a
  contamination penalty unless evaluation is restricted to sealed trace data and
  no vision-language model is used to inspect the data.

## 2. Contamination and Exposure Rules

### Team Exposure Controls

Before selection, each candidate receives an exposure log:

- Who searched for the dataset
- Which public pages were viewed
- Whether any seismic image, sample slice, preview, notebook or downloadable
  artifact was opened
- Whether any file was downloaded
- Whether any checksum, header, statistic or geometry detail was inspected
- Whether any candidate-specific implementation change was made

Permitted before dataset selection:

- Public source-page review
- License and terms review
- High-level metadata review
- Owner contact and quote gathering
- Cost, size and format screening

Prohibited before dataset selection:

- Downloading seismic volumes
- Opening seismic samples
- Inspecting trace headers
- Viewing slices for model-design purposes
- Computing statistics
- Creating masks, partitions or crops
- Tuning normalization, architecture or reconstruction parameters

### Model Exposure Controls

Every model or pretrained component proposed for V2 evaluation must have a
model-exposure declaration:

- Model name and version
- Pretraining dataset statement from the provider or authors where available
- Known seismic-specific training corpora
- Known overlap with candidate survey, basin, source pages, public benchmark
  packs or tutorial images
- Whether weights are natural-image, seismic-specific, synthetic-only or
  project-trained

Automatic disqualifiers:

- The candidate appears in the model's pretraining set.
- The model was trained, validated or demonstrated on the candidate survey.
- The candidate is part of a public benchmark pack already used to tune the
  model or architecture.

Exposure penalties:

- Public benchmark dataset widely used in ML papers or tutorials
- Publicly hosted seismic slices likely present in web-scale training corpora
- Candidate from the same small public benchmark family as F3, such as the
  common F3, Parihaka and Penobscot grouping

### Audit Record

The V2 custodian must preserve:

- Search log
- Source URLs and timestamps
- License snapshots
- Candidate exposure declaration
- Model exposure declarations
- Final selection rationale
- Rejection reasons for non-selected candidates

## 3. Custodian Model

### Roles

V2 Dataset Custodian:

- Holds the raw dataset, converted benchmark volume and sealed evaluation masks
- Performs download, checksum, format conversion and quarantine
- Runs evaluation containers against sealed data
- Returns only approved outputs

Rights Reviewer:

- Confirms that the selected dataset rights permit the proposed sealed benchmark
  workflow
- Confirms whether aggregate metrics and non-image summaries may be published

Project Lead:

- Approves final candidate selection
- Confirms that V2 remains independent from F3 and from model-development data

Development Team:

- May see only approved metadata and evaluation outputs
- Must not access raw V2 data, converted V2 data, masks, slices, headers or
  candidate-specific statistics before release is explicitly authorized

### Metadata Developers May See

Before final model-input contract freeze, developers may see:

- Data domain: post-stack 3D seismic
- Format family: SEG-Y-like trace volume convertible to Zarr
- Vertical axis type: time or depth
- Approximate shape class: small, medium or large
- Approximate sampling class: sparse, normal or dense
- Allowed amplitude dtype after custodian conversion
- Missing-data and null policy in abstract terms
- Evaluation mask family in abstract terms

Developers may not see:

- Exact volume values
- Inline, crossline or time/depth slices
- Exact amplitude histograms or quantiles
- Exact noise spectra
- Exact survey name after selection, if secrecy is required to prevent lookup
- Exact masks or held-out regions
- Headers or coordinates if they reveal the source dataset before approval

### Sealed-Container Evaluation

The benchmark procedure is:

1. Custodian prepares the V2 data under an external controlled root.
2. Custodian converts the approved post-stack volume to the frozen internal
   format.
3. Custodian generates and seals evaluation masks using a recorded seed.
4. Developers submit an evaluation container and model artifacts.
5. Custodian runs the container in a network-disabled environment with
   read-only access to sealed inputs.
6. The container writes only predictions and logs to an approved output mount.
7. Custodian computes metrics independently.
8. Custodian returns approved metrics, runtime logs, failure modes and aggregate
   non-image summaries.

Returned results must not include seismic slices, reconstructed images, masks,
  headers, coordinates or local statistics unless the Rights Reviewer and
  Project Lead explicitly authorize them.

## 4. Candidate Shortlist

This shortlist is based on live source review on 2026-08-07. It is a candidate
selection starting point, not an authorization to download or inspect data.

| Rank | Candidate | Owner / source | Suitability | Legal feasibility | Independence | Cost / access | Preliminary decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Controlled commercial blinded 3D survey, non-North-Sea preferred | TGS, SLB, Viridien or comparable multi-client owner | Very high if post-stack 3D and materially unlike F3 | Requires negotiated rights | Very high if never public and not used in model pretraining | Paid, slower | Best scientific benchmark if budget and rights allow |
| 2 | BOEM / USGS NAMSS Beaufort Sea legacy 3D surveys | BOEM and USGS NAMSS | High transfer value: Arctic offshore, legacy acquisition, different basin | Strong if public-domain status is confirmed per survey | High relative to F3; lower if survey has online slices | Free/open access | Primary public-data candidate |
| 3 | Poseidon 3D, Australia | ConocoPhillips / Geoscience Australia / TGS open data on AWS | High: large North West Shelf 3D with stacks and velocity field | Strong candidate; source states CC BY 3.0 AU for original SEG-Y | Medium-high; public but less central than F3 | Free/open cloud access | Strong fallback public benchmark |
| 4 | UK NSTA / NDR government-funded 3D packages, Rockall or Mid North Sea High family | North Sea Transition Authority | Medium-high if a suitable post-stack 3D volume is selected | Needs survey-level license/terms confirmation | Medium-high if outside common ML benchmark use | Open or repository access | Good if rights and format are clean |
| 5 | Utah FORGE 3D seismic | Utah FORGE Geothermal Data Repository | High transfer geology: onshore geothermal/hard-rock setting | Public research repository, but license must be confirmed | High geologic independence; format may be harder | Free/open access | Scientifically attractive if post-stack product is usable |
| 6 | Equinor Volve seismic | Equinor Volve Data Village | Medium: real North Sea field but still North Sea | Requires Volve license review and terms capture | Medium-low due popularity and regional similarity | Free with terms | Useful secondary benchmark, weak V2 independence |
| 7 | Kahu 3D, New Zealand | New Zealand Petroleum and Minerals / SEG open data pointers | Medium: Taranaki 3D, public, field data | Needs current NZPAM terms and attribution confirmation | Medium; public but less saturated than Parihaka | Free/open after source confirmation | Possible fallback if public exposure acceptable |
| 8 | Parihaka 3D, New Zealand | New Zealand Petroleum and Minerals / public benchmark derivatives | Medium technically; known complex channels | Needs current NZPAM terms and benchmark-license separation | Low-medium due extensive ML benchmark exposure | Free/open | Not preferred for V2 independence |
| 9 | Teapot Dome 3D, Wyoming | Public/tutorial repositories including dGB pointers | Medium-low: onshore and different, but small/tutorial-heavy | Likely feasible, must verify source terms | Low-medium due heavy tutorial use | Free/request access | Diagnostic only unless stronger candidates fail |
| 10 | Penobscot 3D, Nova Scotia | CNSOPB/GSC/dGB public-domain pointers | Medium technically | Likely feasible but source terms must be preserved | Low due common public ML benchmark exposure and clastic passive-margin similarity | Free/request access | Do not choose unless no better candidate survives |

### Source Notes

- Equinor states that the Volve field data set is available for study,
  research and development purposes:
  <https://www.equinor.com/energy/volve-data-sharing>
- AWS Open Data describes Poseidon 3D as near, mid, far and full-stack imaged
  3D seismic, around 2,900 square kilometers, with original SEG-Y licensed as
  CC BY 3.0 AU:
  <https://registry.opendata.aws/tgs-opendata-poseidon/>
- TerraNubis lists Poseidon as an OpendTect project with 3D seismic data, angle
  stacks and wells:
  <https://terranubis.com/datainfo/NW-Shelf-Australia-Poseidon-3D>
- BOEM states recently released Beaufort Sea seismic datasets are public domain
  with no restrictions on use or publication:
  <https://www.boem.gov/newsroom/press-releases/boem-releases-five-beaufort-sea-seismic-survey-datasets>
- USGS describes NAMSS as a marine seismic reflection archive with free and
  open access:
  <https://www.usgs.gov/tools/national-archive-marine-seismic-surveys-namss>
- NSTA describes openly available seismic and well data packages in industry
  standard and workstation-ready formats:
  <https://www.nstauthority.co.uk/data-and-insights/data/themes/seismic/>
- data.gov.uk lists NDR 3D post-stack SEG-Y data available online:
  <https://www.data.gov.uk/dataset/0e1d93f6-4fe9-41de-8321-ab39425dfba8/ndr-3dseis4>
- Utah FORGE GDR submission 1015 describes raw and initially processed 2D and
  3D seismic data, with reprocessed versions linked from the resource:
  <https://gdr.openei.org/submissions/1015>
- SEG Wiki describes Kahu 3D as New Zealand government seismic/well data
  released after confidentiality, with NZPM attribution requirements:
  <https://wiki.seg.org/wiki/Kahu-3D>
- SEG Wiki describes Parihaka 3D as New Zealand Crown Minerals data with full,
  near, mid and far stacks:
  <https://wiki.seg.org/wiki/Parihaka-3D>
- SEG Wiki describes Penobscot 3D as available through the dGB Open Seismic
  Repository under CC BY-SA terms:
  <https://wiki.seg.org/wiki/Penobscot_3D>
- dGB lists Teapot Dome as an onshore 3D seismic and well database used for
  tutorials:
  <https://dgbes.com/resources/data-sets>

## 5. Selection Gate

The V2 benchmark candidate passes only if all mandatory criteria are met.

### Mandatory Pass Criteria

Rights:

- Current license or written authorization is archived.
- Rights Reviewer confirms internal sealed benchmark use is permitted.
- Rights Reviewer confirms whether aggregate metrics may be reported.
- Required attribution, confidentiality and redistribution constraints are
  documented.

Independence:

- Candidate is not F3 or an F3 derivative.
- Candidate differs materially from F3 in at least three required dimensions.
- Candidate has no known overlap with any MVP-01 training, validation,
  pretraining or architecture-selection data.
- Team exposure log contains no prohibited access.

Technical:

- Post-stack 3D trace volume is available.
- Geometry can be reconstructed.
- Minimum usable subvolume requirement is met.
- Conversion to the internal evaluation format is expected to be feasible.
- Data quality is adequate for reconstruction scoring.

Custody:

- Dataset can be held outside Git under custodian control.
- Sealed-container evaluation is legally and technically possible.
- Developers can be restricted to approved metadata and aggregate outputs.

Contamination:

- Model exposure declarations are complete.
- Candidate is not known to be included in seismic foundation-model pretraining
  or the project model's pretraining corpus.
- Public benchmark exposure is either absent or accepted in writing with a
  documented penalty rationale.

### Automatic Fail Criteria

A candidate fails if any of the following occur:

- Rights are ambiguous or incompatible with sealed evaluation.
- Source evidence cannot be preserved.
- The dataset has already been used by the development team for design or tuning.
- The selected model has trained on the candidate.
- Only 2D data, raw gathers or image previews are available.
- Minimum evaluation volume cannot be formed.
- The owner prohibits conversion, derived metrics or internal retention.
- The candidate is too similar to F3 and differs in fewer than three material
  dimensions.

### Ranking Formula

For surviving candidates, rank with a 100-point score:

- Scientific transfer value: 30
- Rights clarity and legal feasibility: 25
- Contamination resistance: 20
- Technical fit for bounded reconstruction: 15
- Cost, access and operational simplicity: 10

Selection requires:

- Total score of at least 75
- No mandatory criterion failed
- Rights Reviewer approval
- Project Lead approval
- Custodian acceptance of sealed operation

## Recommended Next Actions

1. Assign a V2 Dataset Custodian and Rights Reviewer.
2. Open candidate contact and source-evidence records without downloading data.
3. Request terms and sample metadata from the top three candidates:
   controlled commercial blinded 3D, BOEM/USGS NAMSS Beaufort 3D and Poseidon
   3D.
4. Complete a candidate exposure log for every reviewed source.
5. Prepare a signed V2 selection memorandum before any candidate download or
   sample inspection.

Gate B remains prohibited. V2 selection may proceed as a clean-room benchmark
planning activity only.
