"""Six chart families."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from aobs.types import Span, SpanKind, TraceSummary


def _save(fig: Figure, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return out


def spans_per_kind(spans: list[Span], out: Path) -> Path:
    cnt = Counter(s.kind.value for s in spans)
    fig, ax = plt.subplots(figsize=(8, 4))
    kinds = sorted(cnt.keys())
    counts = [cnt[k] for k in kinds]
    ax.bar(kinds, counts, color="#3b6fa1")
    ax.set_ylabel("# spans")
    ax.set_title("Span count by kind")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    return _save(fig, out)


def trace_duration_hist(summaries: list[TraceSummary], out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    arr = np.array([s.total_duration_ms for s in summaries])
    ax.hist(arr, bins=50, color="#5b8d4a", edgecolor="white")
    ax.axvline(
        float(np.percentile(arr, 99)),
        color="#c25a4f",
        linestyle="--",
        label=f"p99={np.percentile(arr, 99):.0f}ms",
    )
    ax.set_xlabel("trace duration (ms)")
    ax.set_ylabel("# traces")
    ax.set_title("Trace duration distribution")
    ax.legend()
    return _save(fig, out)


def cost_by_trace(summaries: list[TraceSummary], out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    arr = np.array([s.total_cost_usd for s in summaries])
    ax.hist(arr * 1e3, bins=50, color="#c25a4f", edgecolor="white")
    ax.set_xlabel("trace cost (USD x 1e3)")
    ax.set_ylabel("# traces")
    ax.set_title("Per-trace cost distribution")
    return _save(fig, out)


def tool_usage_bars(spans: list[Span], out: Path) -> Path:
    tool_calls = [s for s in spans if s.kind == SpanKind.TOOL_CALL]
    cnt = Counter(s.attributes.get("tool", "?") for s in tool_calls)
    fig, ax = plt.subplots(figsize=(7, 4))
    tools = sorted(cnt.keys())
    counts = [cnt[t] for t in tools]
    ax.bar(tools, counts, color="#e9c46a")
    ax.set_ylabel("# tool calls")
    ax.set_title("Tool-call frequency")
    return _save(fig, out)


def success_pie(summaries: list[TraceSummary], out: Path) -> Path:
    s = sum(int(t.success) for t in summaries)
    f = len(summaries) - s
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.pie(
        [s, f], labels=["successful", "errored"], autopct="%1.1f%%", colors=["#5b8d4a", "#c25a4f"]
    )
    ax.set_title("Trace outcomes")
    return _save(fig, out)


def steps_vs_cost_scatter(summaries: list[TraceSummary], out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4.5))
    xs = [s.n_tool_calls + s.n_llm_calls for s in summaries]
    ys = [s.total_cost_usd * 1e3 for s in summaries]
    colors = ["#5b8d4a" if s.success else "#c25a4f" for s in summaries]
    ax.scatter(xs, ys, c=colors, alpha=0.5, s=15)
    ax.set_xlabel("# tool + LLM spans per trace")
    ax.set_ylabel("cost (USD x 1e3)")
    ax.set_title("Trace size vs cost (red = errored)")
    return _save(fig, out)
