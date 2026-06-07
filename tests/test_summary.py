"""Trace summary tests."""

from __future__ import annotations

from aobs.spans.recorder import Recorder, simulate_agent_trace
from aobs.trace.summarize import summarize_trace
from aobs.types import SpanKind


def test_summary_counts_match() -> None:
    r = Recorder()
    simulate_agent_trace("t-1", 1, r)
    s = summarize_trace(r.spans)
    assert s.n_spans == len(r.spans)
    assert s.n_tool_calls == sum(1 for x in r.spans if x.kind == SpanKind.TOOL_CALL)
    assert s.n_llm_calls == sum(1 for x in r.spans if x.kind == SpanKind.LLM_CALL)
    assert s.total_cost_usd >= 0


def test_summary_duration_non_negative() -> None:
    r = Recorder()
    simulate_agent_trace("t-2", 3, r)
    s = summarize_trace(r.spans)
    assert s.total_duration_ms >= 0
