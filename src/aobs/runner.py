"""End-to-end runner."""

from __future__ import annotations

import json
from pathlib import Path

from aobs.spans.recorder import Recorder, simulate_agent_trace
from aobs.trace.summarize import summarize_trace
from aobs.types import TraceSummary
from aobs.viz.charts import (
    cost_by_trace,
    spans_per_kind,
    steps_vs_cost_scatter,
    success_pie,
    tool_usage_bars,
    trace_duration_hist,
)


def run(out_dir: Path, n_traces: int = 1500, seed: int = 17) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    figs = Path("results/figures")
    rec = Recorder()
    for i in range(n_traces):
        simulate_agent_trace(f"tr-{i:05d}", seed + i, rec)
    summaries: list[TraceSummary] = []
    for tid in sorted(rec.trace_ids()):
        summaries.append(summarize_trace(rec.filter(tid)))

    spans_per_kind(rec.spans, figs / "spans_per_kind.png")
    trace_duration_hist(summaries, figs / "duration_hist.png")
    cost_by_trace(summaries, figs / "cost_hist.png")
    tool_usage_bars(rec.spans, figs / "tool_usage.png")
    success_pie(summaries, figs / "success_pie.png")
    steps_vs_cost_scatter(summaries, figs / "steps_cost.png")

    total_cost = sum(s.total_cost_usd for s in summaries)
    success = sum(int(s.success) for s in summaries)
    summary: dict[str, object] = {
        "n_traces": n_traces,
        "n_spans": len(rec.spans),
        "n_successful": success,
        "success_rate": success / max(1, n_traces),
        "total_cost_usd": total_cost,
        "summaries": [s.model_dump() for s in summaries[:50]],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    return summary
