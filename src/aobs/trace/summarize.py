"""Per-trace summary."""

from __future__ import annotations

from aobs.types import Span, SpanKind, TraceSummary


def summarize_trace(spans: list[Span]) -> TraceSummary:
    trace_id = spans[0].trace_id if spans else ""
    n_tool = sum(1 for s in spans if s.kind == SpanKind.TOOL_CALL)
    n_llm = sum(1 for s in spans if s.kind == SpanKind.LLM_CALL)
    total_cost = sum(float(s.attributes.get("cost_usd", 0.0)) for s in spans)
    error_count = sum(1 for s in spans if s.error is not None)
    total_dur = max(s.end_ms for s in spans) - min(s.start_ms for s in spans) if spans else 0.0
    return TraceSummary(
        trace_id=trace_id,
        n_spans=len(spans),
        total_duration_ms=total_dur,
        n_tool_calls=n_tool,
        n_llm_calls=n_llm,
        total_cost_usd=total_cost,
        success=error_count <= 2,
        error_count=error_count,
    )
