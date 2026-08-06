from __future__ import annotations

from pathlib import Path


def test_runtime_source_contains_no_prohibited_network_imports() -> None:
    source = "\n".join(path.read_text(encoding="utf-8") for path in Path("src/mvp01").rglob("*.py"))
    prohibited = ["import requests", "import httpx", "urllib.request", "boto3", "google.cloud"]
    assert not any(item in source for item in prohibited)


def test_ci_and_docker_use_uv_frozen() -> None:
    assert "uv sync --frozen" in Path(".github/workflows/ci.yaml").read_text(encoding="utf-8")
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    assert "uv sync --frozen" in dockerfile
    assert "USER mvp01" in dockerfile
