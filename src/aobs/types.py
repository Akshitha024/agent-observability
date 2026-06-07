"""Types."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class SpanKind(StrEnum):
    AGENT_STEP = "agent.step"
    TOOL_CALL = "tool.call"
    LLM_CALL = "llm.call"
    RETRIEVAL = "retrieval"
    JUDGE = "judge"


class Span(BaseModel):
    trace_id: str
    span_id: str
    parent_id: str | None = None
    kind: SpanKind
    name: str
    start_ms: float
    end_ms: float
    attributes: dict[str, str | int | float | bool] = Field(default_factory=dict)
    error: str | None = None

    @property
    def duration_ms(self) -> float:
        return self.end_ms - self.start_ms


class TraceSummary(BaseModel):
    trace_id: str
    n_spans: int
    total_duration_ms: float
    n_tool_calls: int
    n_llm_calls: int
    total_cost_usd: float
    success: bool
    error_count: int
