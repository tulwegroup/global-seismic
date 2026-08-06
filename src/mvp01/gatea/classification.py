"""Conservative package classification."""

from __future__ import annotations

from pathlib import PurePosixPath

from mvp01.gatea.models import PackageClassification

DERIVED_PATTERNS = (
    "steering",
    "filtered",
    "chimney",
    "impedance",
    "porosity",
    "gamma",
    "fault",
    "similarity",
    "velocity",
    "horizon",
    "well",
    "checkshot",
    "marker",
    "2d",
    "neural",
    "interpret",
)


def classify_package_path(relative_path: str) -> tuple[PackageClassification, str]:
    """Classify one package path with fail-closed automatic rules."""

    name = PurePosixPath(relative_path).name
    lower = relative_path.lower()
    if name == "1_Original_Seismic.cbvs":
        return PackageClassification.REFERENCE_CANDIDATE, "Exact approved reference CBVS name."
    if any(pattern in lower for pattern in DERIVED_PATTERNS):
        return PackageClassification.QUARANTINED_DERIVED, "Known derived or interpretation pattern."
    return (
        PackageClassification.UNKNOWN_REQUIRES_REVIEW,
        "No automatic Gate-A approval rule matched.",
    )


def is_clean_allowed(classification: PackageClassification) -> bool:
    """Return whether a final reviewed classification may enter the clean candidate."""

    return classification in {
        PackageClassification.REFERENCE_CANDIDATE,
        PackageClassification.REQUIRED_GEOMETRY,
    }
