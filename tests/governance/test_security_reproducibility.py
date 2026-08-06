from __future__ import annotations

from pathlib import Path


def test_runtime_source_contains_no_prohibited_network_imports() -> None:
    prohibited = ["import requests", "urllib.request", "boto3", "google.cloud"]
    for path in Path("src/mvp01").rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        assert not any(item in source for item in prohibited)
        if "import httpx" in source:
            assert path.as_posix() == "src/mvp01/gatea/download.py"


def test_ci_and_docker_use_uv_frozen() -> None:
    assert "uv sync --frozen" in Path(".github/workflows/ci.yaml").read_text(encoding="utf-8")
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    assert "uv sync --frozen" in dockerfile
    assert "USER mvp01" in dockerfile
    gatea_dockerfile = Path("Dockerfile.gatea")
    if gatea_dockerfile.exists():
        text = gatea_dockerfile.read_text(encoding="utf-8")
        assert "uv sync --frozen --extra gatea" in text
        assert "USER 10001" in text or "USER mvp01" in text
