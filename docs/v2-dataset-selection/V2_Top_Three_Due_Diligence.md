# V2 Top Three Due Diligence

Status: draft

Prepared: 2026-08-07

## 1. Viridien Zambezi Delta Offshore 3D

### Scientific

Evidence status: VERIFIED for named 3D broadband survey opportunity and PSDM
product language; UNVERIFIED for exact benchmarkable post-stack product and
sealed-evaluation rights.

Source:

- https://www.viridiengroup.com/data/seismic-data/zambezi-delta-offshore-seismic-survey

Viridien's Zambezi Delta Offshore Seismic Survey is a controlled commercial
offshore Mozambique 3D broadband survey opportunity. The source page describes
over 15,000 square kilometers of 3D broadband data and a high-quality PSDM
product.

Why it tests transfer beyond F3:

- Offshore Mozambique rather than Netherlands North Sea
- Deepwater delta and Beira High context
- Strong structural and stratigraphic contrast
- Different processing and imaging domain
- Controlled commercial status supports stronger blind validation

Expected difficulty:

- Large survey and storage requirements
- Possible depth-domain protocol implications
- Complex stratigraphic and structural setting

Compatibility concerns:

- Exact post-stack benchmark product not confirmed from public page
- Time/depth domain unknown
- Sample interval, bin spacing and volume dimensions unknown

### Independence

Exposure class: E1, pending owner confirmation.

Searches performed included Zambezi Delta Offshore seismic plus machine
learning, deep learning, seismic interpolation, seismic reconstruction,
denoising, neural network, GitHub, Kaggle, Hugging Face, Zenodo and arXiv
terms.

Result:

```text
No material public ML benchmark exposure identified in the searches performed
as of 2026-08-07.
```

This is not proof of no exposure.

### Rights

Rights class: R2.

The survey appears to be controlled commercial data. Owner confirmation is
required for:

- Sealed evaluation
- Custodian-held processing
- Running a frozen model container
- Retaining predictions and logs
- Publishing aggregate metrics
- Any limited images
- Data deletion or retention
- Commercial reference to benchmark results

### Operational

Likely custodian options:

- TGS-hosted evaluation
- TGS-approved neutral evaluator
- Project custodian under license

Likely cost: paid commercial license or evaluation agreement.

Likely timeline: weeks to months depending on commercial and legal review.

### Unknowns Requiring Owner Confirmation

- Specific post-stack migrated products
- Time or depth domain
- Survey dimensions and sampling
- Format and delivery mechanism
- Rights for sealed evaluation
- Whether aggregate metrics can be disclosed
- Whether model weights can leave the evaluation environment

## 2. BOEM / USGS NAMSS Beaufort Sea 3D Survey Package

### Scientific

Evidence status: VERIFIED for BOEM release of five Beaufort Sea seismic survey
datasets and USGS NAMSS archive role; UNVERIFIED for specific post-stack
migrated 3D product.

Sources:

- https://www.boem.gov/newsroom/press-releases/boem-releases-five-beaufort-sea-seismic-survey-datasets
- https://www.usgs.gov/tools/national-archive-marine-seismic-surveys-namss

The Beaufort Sea package is attractive because it is an Arctic offshore setting
with likely strong contrast from F3 in geography, acquisition context,
processing vintage and noise regime.

Why it tests transfer beyond F3:

- Arctic offshore shelf rather than Netherlands offshore North Sea
- Legacy survey history may create different processing and noise conditions
- Public-domain government source may support auditability

Expected difficulty:

- Legacy acquisition and processing may be less uniform
- Survey-level files may not include the exact post-stack migrated product
  required
- Data package size and format may require careful custodian handling

Compatibility concerns:

- Survey names and product inventory must be confirmed at package level
- Post-stack migrated volume availability is not yet verified
- Geometry and sample metadata require package documentation

### Independence

Exposure class: E2.

Searches performed included Beaufort Sea 3D seismic plus machine learning,
deep learning, interpolation, reconstruction, denoising, neural network,
GitHub, Kaggle, Hugging Face, Zenodo and arXiv terms.

Result:

```text
No material public ML benchmark exposure identified in the searches performed
as of 2026-08-07.
```

Because the data appears public, unknown web-scale model exposure remains a
risk. It is therefore a fallback rather than a primary E0/E1 dataset.

### Rights

Rights class: R0/R2 pending survey-level confirmation.

BOEM states the released Beaufort Sea datasets are public domain with no
restrictions on use or publication. That is strong, but the exact package,
source records and any NAMSS-specific metadata terms must still be archived.

### Operational

Likely custodian options:

- Project-appointed V2 custodian
- USGS/NAMSS data source plus local controlled evaluation root

Likely cost: free public access.

Likely timeline: days to weeks once a package-level product is identified.

### Unknowns Requiring Confirmation

- Exact survey identifiers in the released package
- Presence of a post-stack migrated 3D amplitude volume
- Format, geometry and sample metadata
- Any attribution or repository-use requirements
- Package size and storage requirements

## 3. Poseidon 3D

### Scientific

Evidence status: VERIFIED for large 3D imaged seismic stack products from AWS
Open Data; VERIFIED for TerraNubis project listing.

Sources:

- https://registry.opendata.aws/tgs-opendata-poseidon/
- https://terranubis.com/datainfo/NW-Shelf-Australia-Poseidon-3D

AWS Open Data describes Poseidon 3D as a large 3D seismic dataset with near,
mid, far and full-stack imaged seismic, approximately 2,900 square kilometers,
and original SEG-Y under CC BY 3.0 AU.

Why it tests transfer beyond F3:

- Australian North West Shelf rather than Netherlands offshore North Sea
- Larger survey scale
- Different geological province
- Multiple stack products exist, though V2 should freeze one stack

Expected difficulty:

- Public data exposure risk
- Possible temptation to tune around public metadata or examples
- Exact sampling and geometry must be preserved from official metadata

Compatibility concerns:

- Must freeze exactly one post-stack product for the benchmark
- Must avoid using public slices or tutorial examples for model design
- Need confirm attribution and derived-output rights from current terms

### Independence

Exposure class: E2.

Searches performed included Poseidon 3D plus machine learning, deep learning,
seismic interpolation, seismic reconstruction, denoising, neural network,
GitHub, Kaggle, Hugging Face, Zenodo and arXiv terms.

Result:

```text
Some public data exposure is present because Poseidon is an open dataset.
No evidence was found in the searches performed on 2026-08-07 that it is as
standard a seismic ML benchmark as F3, Parihaka or Penobscot.
```

It is not eligible as the strongest primary if an E0/E1 candidate can be
secured.

### Rights

Rights class: R0/R2.

The AWS Open Data page states original SEG-Y is CC BY 3.0 AU. A Rights Reviewer
must archive the current license text and confirm:

- Internal sealed evaluation is compatible
- Aggregate metrics may be published
- Derived predictions and logs may be retained
- Attribution obligations are satisfied
- Any AWS/TGS hosting terms do not impose additional restrictions

### Operational

Likely custodian options:

- Project-appointed V2 custodian
- Cloud-based controlled evaluation root

Likely cost: free open data, with storage and compute costs.

Likely timeline: short after rights review and exposure declaration.

### Unknowns Requiring Confirmation

- Current license text and attribution requirements
- Exact sampling, CRS, dimensions and geometry
- Full ML exposure depth
- Whether public availability creates unacceptable contamination risk for the
  final model family
