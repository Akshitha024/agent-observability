"""Span recorder. In-memory; mirrors the OTEL SDK row shape so a real exporter
can be wired in by changing one function."""

from __future__ import annotations

import random
import uuid
from dataclasses import dataclass, field

from aobs.types import Span, SpanKind


@dataclass
class Recorder:
    spans: list[Span] = field(default_factory=list)

    def emit(self, span: Span) -> None:
        self.spans.append(span)

    def filter(self, trace_id: str) -> list[Span]:
        return [s for s in self.spans if s.trace_id == trace_id]

    def trace_ids(self) -> set[str]:
        return {s.trace_id for s in self.spans}


def simulate_agent_trace(trace_id: str, seed: int, recorder: Recorder) -> bool:
    """Run a synthetic agent trajectory and emit OTEL-shaped spans.

    Returns True if the trajectory completed successfully (no errors).
    """
    rng = random.Random(seed)
    t = rng.uniform(0, 100.0)
    root = Span(
        trace_id=trace_id,
        span_id=uuid.uuid4().hex[:16],
        kind=SpanKind.AGENT_STEP,
        name="agent.run",
        start_ms=t,
        end_ms=t,  # update at end
    )
    n_steps = rng.randint(3, 12)
    success = True
    error_count = 0
    cost = 0.0
    for step in range(n_steps):
        step_id = uuid.uuid4().hex[:16]
        s_start = t + rng.uniform(1, 5)
        # LLM call
        llm = Span(
            trace_id=trace_id,
            span_id=uuid.uuid4().hex[:16],
            parent_id=step_id,
            kind=SpanKind.LLM_CALL,
            name="llm.complete",
            start_ms=s_start,
            end_ms=s_start + rng.uniform(20, 200),
            attributes={"tokens_in": rng.randint(100, 2000), "tokens_out": rng.randint(50, 500)},
        )
        t_in = int(llm.attributes["tokens_in"])
        t_out = int(llm.attributes["tokens_out"])
        c = t_in * 2.5e-6 + t_out * 10e-6
        llm.attributes["cost_usd"] = c
        cost += c
        recorder.emit(llm)
        t = llm.end_ms
        # Tool call (sometimes)
        if rng.random() < 0.7:
            tool_kind = rng.choice(["search", "retrieve", "calculate", "fetch"])
            tool = Span(
                trace_id=trace_id,
                span_id=uuid.uuid4().hex[:16],
                parent_id=step_id,
                kind=SpanKind.TOOL_CALL,
                name=f"tool.{tool_kind}",
                start_ms=t,
                end_ms=t + rng.uniform(5, 80),
                attributes={"tool": tool_kind, "success": rng.random() < 0.95},
            )
            if not tool.attributes["success"]:
                tool.error = "tool returned 500"
                error_count += 1
            recorder.emit(tool)
            t = tool.end_ms
        # Wrap the step span
        step_span = Span(
            trace_id=trace_id,
            span_id=step_id,
            parent_id=root.span_id,
            kind=SpanKind.AGENT_STEP,
            name=f"step.{step}",
            start_ms=s_start,
            end_ms=t,
            attributes={"step": step},
        )
        recorder.emit(step_span)
        if error_count > 2:
            success = False
            break
    root.end_ms = t
    root.attributes = {"n_steps": step + 1, "total_cost_usd": cost}
    recorder.emit(root)
    return success
