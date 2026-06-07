"""Runner smoke."""

from __future__ import annotations

from pathlib import Path

from aobs.runner import run


def test_runner_smoke(tmp_path: Path) -> None:
    s = run(tmp_path / "out", n_traces=50, seed=1)
    assert s["n_traces"] == 50
    assert s["n_spans"] > 0
    assert (tmp_path / "out" / "summary.json").exists()
