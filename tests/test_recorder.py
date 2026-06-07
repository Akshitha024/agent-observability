"""Recorder tests."""

from __future__ import annotations

from aobs.spans.recorder import Recorder, simulate_agent_trace


def test_recorder_collects_spans() -> None:
    r = Recorder()
    simulate_agent_trace("t-1", seed=1, recorder=r)
    assert len(r.spans) > 0


def test_filter_returns_only_one_trace() -> None:
    r = Recorder()
    simulate_agent_trace("t-1", 1, r)
    simulate_agent_trace("t-2", 2, r)
    only_t1 = r.filter("t-1")
    assert {s.trace_id for s in only_t1} == {"t-1"}


def test_trace_ids_match_emitted() -> None:
    r = Recorder()
    for i in range(5):
        simulate_agent_trace(f"t-{i}", i, r)
    assert r.trace_ids() == {f"t-{i}" for i in range(5)}
