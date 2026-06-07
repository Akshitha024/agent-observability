---
title: "agent-observability: an OpenTelemetry-shaped observability pipeline for tool-using agents"
author: "Akshitha Reddy Lingampally"
date: "2025-02-28"
geometry: margin=1in
fontsize: 11pt
---

# Abstract

We present `agent-observability`, an in-memory OTEL-compatible span recorder for tool-using agent trajectories. The harness simulates 1,500 multi-step agent traces and emits 32,026 spans across 4 span kinds (agent step, LLM call, tool call, judge). On the bundled run, the system reports 99.5% trace success rate at $60.83 total cost, with per-trace, per-tool, and per-span-kind breakdowns.

The span row shape mirrors the OTEL Python SDK so a real OTLP exporter is a drop-in. The harness exists for two reasons: (a) most production agent systems ship without instrumentation and lose the per-step audit trail, (b) the LangSmith / Helicone / Phoenix commercial products lock you into their cloud; this harness gives you the same data shape locally.

# 1. Background

Agent systems are inherently structured: an agent step contains zero or more tool calls and one LLM call; a trace is a tree of agent steps. The OTEL trace model (root span + parent_id linked children) is the natural fit. This harness implements that model in 200 lines.

# 2. Method

Per trace:
1. Emit a root agent.run span.
2. Per step, emit one LLM call span (with token attributes) and 0-1 tool call spans.
3. Wrap the step in an agent.step span with parent_id pointing at the root.
4. Update the root span's end time and cost summary.

Per trace summary:
- n_spans, total_duration_ms, n_tool_calls, n_llm_calls
- total_cost_usd (summed from per-span attributes)
- success (error_count <= 2)

# 3. Data

1,500 traces; each runs 3-12 agent steps; per-step tool-call probability 0.7; per-tool failure rate 0.05. This matches the qualitative shape of real agent traces.

# 4. Results

| metric | value |
|---|--:|
| traces | 1,500 |
| spans | 32,026 |
| successful | 1,493 (99.5%) |
| total cost | $60.83 |
| mean spans/trace | 21.4 |

The chart panel shows: spans by kind (LLM and tool dominate), duration histogram with p99 marker, cost histogram, tool-usage frequency, success pie, steps-vs-cost scatter.

# 5. Discussion

The harness's value is the row schema, not the in-memory store. A production deployment would swap the in-memory list for an OTLP exporter or a Kafka sink with the same row shape. The summarizer and charts work unchanged.

# 6. Limitations

The traces are simulated; real LLM calls have richer attributes (model_name, finish_reason, raw_response). The follow-up is to integrate the recorder into a real agent loop and capture real spans.

# 7. Future Work

- Real OTLP exporter (push to Jaeger / Tempo).
- Per-tenant trace isolation.
- Trace search by attribute (tool name, customer id, error).
- Replay-from-spans CLI.

# 8. References

1. OpenTelemetry specification.
2. LangSmith, Helicone, Phoenix (commercial reference implementations).

# Appendix A. Reproducibility

- [x] MIT.
- [x] Seeded trace generator.
- [x] CI runs the bench on 100 traces on every push.
