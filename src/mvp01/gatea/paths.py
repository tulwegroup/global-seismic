"""External Gate-A storage root management."""

from __future__ import annotations

import os
import stat
from pathlib import Path

from mvp01.gatea.models import GateAError

GATEA_DIRS = (
    "approval",
    "source_immutable",
    "terms",
    "quarantine",
    "clean_candidate",
    "segy_audit",
    "zarr_candidate",
    "evidence",
    "logs",
    "reports",
    "temporary",
)


def repo_root() -> Path:
    """Return the current repository root."""

    return Path.cwd().resolve()


def gatea_root_from_env() -> Path:
    """Read and validate GATEA_ROOT."""

    raw = os.environ.get("GATEA_ROOT")
    if raw is None or raw.strip() == "":
        raise GateAError("GATEA_ROOT is not set.")
    root = Path(raw)
    validate_gatea_root(root)
    return root.resolve()


def validate_gatea_root(root: Path) -> None:
    """Validate that a Gate-A root is external and controlled."""

    if not root.is_absolute():
        raise GateAError("GATEA_ROOT must be an absolute path.")
    if root.is_symlink():
        raise GateAError("GATEA_ROOT must not be a symlink.")
    if not root.exists() or not root.is_dir():
        raise GateAError("GATEA_ROOT must exist and be a directory.")
    resolved = root.resolve()
    current_repo = repo_root()
    if resolved == current_repo or current_repo in resolved.parents:
        raise GateAError("GATEA_ROOT must not be inside the Git repository.")
    mode = root.stat().st_mode
    if os.name != "nt" and mode & stat.S_IWOTH:
        raise GateAError("GATEA_ROOT must not be world-writable.")


def ensure_gatea_layout(root: Path) -> dict[str, Path]:
    """Create the required Gate-A directory layout."""

    validate_gatea_root(root)
    paths = {name: root / name for name in GATEA_DIRS}
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths
