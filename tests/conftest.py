from __future__ import annotations

import shutil
from pathlib import Path

import pytest


@pytest.fixture()
def isolated_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = Path(__file__).resolve().parents[1]
    shutil.copytree(root / "configs", tmp_path / "configs")
    for rel in [
        "data/registry",
        "data/provenance",
        "data/synthetic",
        "data/predictions",
        "data/temporary",
    ]:
        (tmp_path / rel).mkdir(parents=True, exist_ok=True)
    monkeypatch.chdir(tmp_path)
    return tmp_path
