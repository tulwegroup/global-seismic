from __future__ import annotations

import sys
import types
from pathlib import Path

import pytest

from mvp01.gatea import download as download_module
from mvp01.gatea.download import download_approved_source
from tests.gatea.test_approval import make_root, write_valid_approval


class FakeResponse:
    def __init__(self, body: bytes, status_code: int = 200) -> None:
        self.body = body
        self.status_code = status_code
        self.headers = {"content-type": "application/gzip"}

    def iter_bytes(self, chunk_size: int) -> list[bytes]:
        return [self.body]

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError("http error")


class FakeClient:
    def __init__(self, follow_redirects: bool, verify: bool, timeout: float) -> None:
        assert follow_redirects is False
        assert verify is True
        assert timeout == 30.0

    def __enter__(self) -> FakeClient:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def get(self, url: str) -> FakeResponse:
        assert url == "https://approved.example/f3.tar.gz"
        return FakeResponse(b"synthetic archive bytes")


def test_download_success_with_fake_httpx(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = make_root(tmp_path, monkeypatch)
    write_valid_approval(root)
    monkeypatch.setenv("MVP01_OPERATOR_ID", "custodian")
    monkeypatch.setattr(download_module, "check_permission", lambda *args, **kwargs: None)
    fake_httpx = types.SimpleNamespace(Client=FakeClient)
    monkeypatch.setitem(sys.modules, "httpx", fake_httpx)
    path = download_approved_source()
    assert path.exists()
    assert path.read_bytes() == b"synthetic archive bytes"
    assert not (root / "temporary/f3.tar.gz.partial").exists()
