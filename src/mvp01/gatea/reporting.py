"""Gate-A close-out reporting."""

from __future__ import annotations

from pathlib import Path

from mvp01.gatea.evidence import build_evidence_bundle
from mvp01.gatea.paths import ensure_gatea_layout, gatea_root_from_env
from mvp01.governance.gates import load_and_validate_project_state


def write_closeout_report(*, ready: bool = False) -> Path:
    """Write the Gate-A close-out report without approving Gate B."""

    root = gatea_root_from_env()
    paths = ensure_gatea_layout(root)
    _bundle, checksum = build_evidence_bundle()
    state = load_and_validate_project_state()
    recommendation = "READY_FOR_HUMAN_GATE_B_REVIEW" if ready else "NOT_READY_FOR_GATE_B_REVIEW"
    sections = [
        "Executive status",
        "Approval validation",
        "Rights evidence",
        "Source download",
        "Source-package integrity",
        "Package inventory",
        "Quarantine",
        "Clean candidate",
        "CBVS inspection",
        "SEG-Y export",
        "SEG-Y validation",
        "Zarr conversion",
        "Numerical integrity",
        "Geometry integrity",
        "Clean-room verification",
        "Evidence-bundle checksum",
        "Deviations",
        "Outstanding risks",
        "Gate-B readiness recommendation",
        "Explicit statement that Gate B remains unapproved",
    ]
    body = ["# Gate-A Close-Out Report\n"]
    for section in sections:
        body.append(f"## {section}\n")
        if section == "Evidence-bundle checksum":
            body.append(f"{checksum}\n")
        elif section == "Gate-B readiness recommendation":
            body.append(f"{recommendation}\n")
        elif section == "Explicit statement that Gate B remains unapproved":
            body.append(f"Gate B approved: {state.gate_b.approved}\n")
        else:
            body.append("Recorded by Gate-A tooling; custodian review required where applicable.\n")
    path = paths["reports"] / "gate_a_closeout_report.md"
    path.write_text("\n".join(body), encoding="utf-8")
    return path
