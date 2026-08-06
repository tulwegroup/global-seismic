"""Local MLflow tracking placeholder constrained to synthetic Phase-0 data."""

from __future__ import annotations


def tracking_uri() -> str:
    """Return the local-only tracking URI."""

    return "file:./mlruns"
