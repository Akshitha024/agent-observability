"""Typer CLI."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console

from aobs.runner import run

app = typer.Typer(no_args_is_help=True, help="Agent OTEL-style observability harness.")
console = Console()


@app.command()
def info() -> None:
    console.print("agent-observability: see `aobs bench --help`.")


@app.command()
def bench(
    out_dir: Path = typer.Option(Path("runs/latest")),
    n: int = typer.Option(1500),
    seed: int = typer.Option(17),
) -> None:
    res = run(out_dir, n_traces=n, seed=seed)
    console.print_json(json.dumps({k: v for k, v in res.items() if k != "summaries"}, default=str))


if __name__ == "__main__":
    app()
