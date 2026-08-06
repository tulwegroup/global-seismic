from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from mvp01.cli import app
from mvp01.gatea.download import validate_download_url
from mvp01.gatea.models import GateAError
from tests.gatea.test_approval import make_root, write_valid_approval


def test_gatea_root_must_be_external(isolated_project, monkeypatch: pytest.MonkeyPatch) -> None:  # type: ignore[no-untyped-def]
    inside = Path.cwd() / "controlled"
    inside.mkdir()
    monkeypatch.setenv("GATEA_ROOT", str(inside))
    result = CliRunner().invoke(app, ["gatea", "status"])
    assert result.exit_code == 1
    assert "must not be inside" in result.stderr


def test_download_url_policy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = make_root(tmp_path, monkeypatch)
    write_valid_approval(root)
    monkeypatch.setenv("MVP01_OPERATOR_ID", "custodian")
    from mvp01.gatea.approval import validate_gatea_approval
    from mvp01.governance.models import Operation

    approval = validate_gatea_approval(root=root, operation=Operation.DOWNLOAD_F3)
    validate_download_url("https://approved.example/f3.tar.gz", approval)
    bad_urls = [
        "http://approved.example/f3.tar.gz",
        "https://user:pass@approved.example/f3.tar.gz",
        "https://localhost/f3.tar.gz",
        "https://10.0.0.1/f3.tar.gz",
        "https://evil.example/f3.tar.gz",
        "ftp://approved.example/f3.tar.gz",
        "file:///tmp/f3.tar.gz",
        "https://approved.example:444/f3.tar.gz",
    ]
    for url in bad_urls:
        with pytest.raises(GateAError):
            validate_download_url(url, approval)


def test_gatea_download_fails_before_gate_a(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_root(tmp_path, monkeypatch)
    write_valid_approval(root)
    monkeypatch.setenv("MVP01_OPERATOR_ID", "custodian")
    result = CliRunner().invoke(app, ["gatea", "download"])
    assert result.exit_code == 1
    assert "GATE_A_REQUIRED" in result.stderr
