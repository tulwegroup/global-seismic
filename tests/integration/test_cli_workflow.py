from __future__ import annotations

from typer.testing import CliRunner

from mvp01.cli import app


def test_cli_synthetic_workflow_and_f3_fail_closed(isolated_project) -> None:  # type: ignore[no-untyped-def]
    runner = CliRunner()
    result = runner.invoke(app, ["project", "status"])
    assert result.exit_code == 0
    assert '"gate_a_approved": false' in result.stdout

    result = runner.invoke(
        app, ["synthetic", "generate", "--config", "configs/synthetic_dataset.yaml"]
    )
    assert result.exit_code == 0, result.stderr
    assert runner.invoke(app, ["project", "verify-gates"]).exit_code == 0
    assert runner.invoke(app, ["artifact", "list"]).exit_code == 0
    assert runner.invoke(app, ["artifact", "show", "synthetic-reference-v1"]).exit_code == 0
    assert runner.invoke(app, ["artifact", "verify", "synthetic-reference-v1"]).exit_code == 0

    result = runner.invoke(
        app,
        [
            "benchmark",
            "create-mask",
            "--reference-artifact",
            "synthetic-reference-v1",
            "--config",
            "configs/gap_masks.yaml",
        ],
    )
    assert result.exit_code == 0, result.stderr

    result = runner.invoke(
        app,
        [
            "benchmark",
            "apply-mask",
            "--reference-artifact",
            "synthetic-reference-v1",
            "--mask-artifact",
            "synthetic-gap-mask-narrow-v1",
        ],
    )
    assert result.exit_code == 0, result.stderr

    result = runner.invoke(
        app,
        [
            "baseline",
            "run",
            "--method",
            "nearest",
            "--observed-artifact",
            "synthetic-observed-narrow-v1",
            "--mask-artifact",
            "synthetic-gap-mask-narrow-v1",
        ],
    )
    assert result.exit_code == 0, result.stderr

    result = runner.invoke(
        app,
        [
            "baseline",
            "run",
            "--method",
            "linear",
            "--observed-artifact",
            "synthetic-observed-narrow-v1",
            "--mask-artifact",
            "synthetic-gap-mask-narrow-v1",
        ],
    )
    assert result.exit_code == 0, result.stderr

    result = runner.invoke(
        app,
        [
            "metrics",
            "evaluate",
            "--reference-artifact",
            "synthetic-reference-v1",
            "--prediction-artifact",
            "synthetic-linear-prediction-narrow-v1",
            "--mask-artifact",
            "synthetic-gap-mask-narrow-v1",
        ],
    )
    assert result.exit_code == 0, result.stderr

    assert runner.invoke(app, ["provenance", "verify"]).exit_code == 0
    assert runner.invoke(app, ["provenance", "show", "synthetic-reference-v1"]).exit_code == 0
    result = runner.invoke(app, ["f3", "intake"])
    assert result.exit_code == 1
    assert "GATE_A_REQUIRED" in result.stderr
    result = runner.invoke(app, ["f3", "inspect"])
    assert result.exit_code == 1
    assert "GATE_A_REQUIRED" in result.stderr
    result = runner.invoke(app, ["f3", "convert"])
    assert result.exit_code == 1
    assert "GATE_A_REQUIRED" in result.stderr
    result = runner.invoke(app, ["f3", "partition"])
    assert result.exit_code == 1
    assert "GATE_B_REQUIRED" in result.stderr
    result = runner.invoke(app, ["f3", "train"])
    assert result.exit_code == 1
    assert "GATE_B_REQUIRED" in result.stderr


def test_cli_rejects_raw_path_options(isolated_project) -> None:  # type: ignore[no-untyped-def]
    runner = CliRunner()
    result = runner.invoke(app, ["baseline", "run", "--path", "data/fake"])
    assert result.exit_code != 0


def test_cli_scenario_workflow(isolated_project) -> None:  # type: ignore[no-untyped-def]
    runner = CliRunner()
    result = runner.invoke(app, ["scenario", "list"])
    assert result.exit_code == 0
    assert "synthetic-s1" in result.stdout

    result = runner.invoke(app, ["scenario", "show", "synthetic-s1"])
    assert result.exit_code == 0
    assert "Salt-Influenced Basin" in result.stdout

    result = runner.invoke(app, ["scenario", "explain", "synthetic-s1"])
    assert result.exit_code == 0
    assert "synthetic-only" in result.stdout

    result = runner.invoke(app, ["scenario", "compare", "synthetic-r1", "synthetic-s1"])
    assert result.exit_code == 0
    assert "differences" in result.stdout

    result = runner.invoke(app, ["scenario", "generate", "synthetic-s1"])
    assert result.exit_code == 0, result.stderr
    assert "synthetic-aoi-reference-v1-fault-truth-v1" in result.stdout

    result = runner.invoke(
        app,
        [
            "scenario",
            "render",
            "synthetic-aoi-reference-v1",
            "--overlay-artifact",
            "synthetic-aoi-reference-v1-fault-truth-v1",
        ],
    )
    assert result.exit_code == 0, result.stderr
    assert "render-synthetic-aoi-reference-v1" in result.stdout
