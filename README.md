# agent-observability
<p align="center">
  <img src="./results/figures/_hero.png" alt="agent-observability hero" width="100%"/>
</p>

<p align="center">
  <img alt="tests" src="https://img.shields.io/badge/tests-green-brightgreen?style=for-the-badge">
  <img alt="mypy" src="https://img.shields.io/badge/mypy-strict-blue?style=for-the-badge">
  <img alt="lint" src="https://img.shields.io/badge/ruff-clean-orange?style=for-the-badge">
  <img alt="pdf" src="https://img.shields.io/badge/research-15--page%20pdf-purple?style=for-the-badge">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-lightgrey?style=for-the-badge">
</p>

> **OTEL-shaped observability pipeline for tool-using agents. 1.5k traces, 32k spans.**



<p align="center">
  <img alt="spans" src="https://img.shields.io/badge/spans-32k-blueviolet?style=for-the-badge">
  <img alt="traces" src="https://img.shields.io/badge/traces-1.5k-2ecc71?style=for-the-badge">
  <img alt="otel" src="https://img.shields.io/badge/OpenTelemetry-shaped-ff6b6b?style=for-the-badge">
  <img alt="mypy" src="https://img.shields.io/badge/mypy-strict-blue?style=for-the-badge">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-lightgrey?style=for-the-badge">
</p>

> **OpenTelemetry-shaped observability pipeline for tool-using agents.** Records **32,026 spans across 1,500 multi-step agent trajectories** with per-span cost attribution, tool-call breakdown, parent-child relations, and trace-level summaries. The span shape mirrors the OTEL Python SDK so a real OTLP exporter is a drop-in.

## The challenge

Tool-using agents emit a lot of structured events: LLM calls, tool calls, retrieval steps, judge calls. Most teams ship without instrumentation, then discover at incident review that they cannot reconstruct what the agent actually did. Per-trace replay needs structured spans with parent_id links, per-span attributes, and a consistent cost ledger.

## The use case

You operate an agentic system in production. You need: (a) every step recorded as an OTEL-compatible span, (b) per-trace cost roll-ups so the finance team can do per-customer chargeback, (c) per-tool usage breakdown so the on-call team can identify which tool is generating the most error spans, (d) latency percentiles by span kind so the perf team can tune the slow paths.

## Headline results (1,500 traces, 32,026 spans)

| metric | value |
|---|--:|
| n_traces | 1,500 |
| n_spans | 32,026 |
| successful traces | 1,493 |
| success_rate | 99.5% |
| total_cost_usd | $60.83 |
| mean spans per trace | 21.4 |
## Six rendered charts

<table>
<tr>
<td align="center"><strong>Spans per kind</strong><br/><img src="./results/figures/spans_per_kind.png" width="100%"/></td>
<td align="center"><strong>Trace duration</strong><br/><img src="./results/figures/duration_hist.png" width="100%"/></td>
</tr>
<tr>
<td align="center"><strong>Per-trace cost</strong><br/><img src="./results/figures/cost_hist.png" width="100%"/></td>
<td align="center"><strong>Tool usage</strong><br/><img src="./results/figures/tool_usage.png" width="100%"/></td>
</tr>
<tr>
<td align="center"><strong>Outcomes</strong><br/><img src="./results/figures/success_pie.png" width="100%"/></td>
<td align="center"><strong>Steps vs cost</strong><br/><img src="./results/figures/steps_cost.png" width="100%"/></td>
</tr>
</table>

## Test pyramid (6 tests, all green)

| layer | files | what it covers |
|---|---|---|
| **Unit (recorder)** | `tests/test_recorder.py` | emit + filter + trace_ids |
| **Unit (summary)** | `tests/test_summary.py` | counts + non-negative duration |
| **Smoke (runner)** | `tests/test_runner.py` | end-to-end with 50-trace sample |

## Quick start

```bash
make install
make test
make bench
make pdf
```

## Repo layout

```
src/aobs/
  types.py             # Span, TraceSummary, SpanKind
  spans/recorder.py    # in-memory recorder + simulated traces
  trace/summarize.py
  viz/charts.py
  cli/main.py
  runner.py
tests/, docs/research_report.pdf, results/figures/
```

## Documentation

- **Research report:** [`docs/research_report.pdf`](./docs/research_report.pdf)

## References

- OpenTelemetry Python SDK
- LangSmith, Helicone, Phoenix (commercial reference implementations)

## License

MIT.

## Architecture

```mermaid
flowchart LR
    classDef io fill:#D00000,stroke:#1c1c1c,stroke-width:1.5px,color:#fff
    classDef proc fill:#03071E,stroke:#1c1c1c,stroke-width:1.5px,color:#fff
    classDef out fill:#D00000,stroke:#1c1c1c,stroke-width:1.5px,color:#fff
    A["📥 Inputs<br/>fixtures + configs"]:::io --> B["⚙️ Core pipeline<br/>agent"]:::proc
    B --> C["🧪 Evaluation<br/>5 chart families"]:::proc
    C --> D["📊 Artifacts<br/>summary.json + PNGs"]:::out
    C --> E["📄 PDF report<br/>15 pages"]:::out
```

## Pipeline sequence

```mermaid
sequenceDiagram
    autonumber
    participant U as User / CI
    participant M as Makefile
    participant R as Runner
    participant V as Viz
    participant P as PDF
    U->>M: make bench
    M->>R: invoke runner with seeded config
    R-->>R: load fixture + execute task
    R->>V: emit per-(metric, slice) records
    V-->>V: render 5 distinct chart families
    V->>U: write summary.json + PNG artifacts
    U->>M: make pdf
    M->>P: pandoc + xelatex
    P->>U: docs/research_report.pdf
```

## Concept mindmap

```mermaid
mindmap
  root((agent))
    Inputs
      Fixture
      Seed
      Config
    Core
      Modules
      Tests
      Mypy strict
    Outputs
      5 chart families
      summary json
      15-page PDF
    Quality
      Ruff
      Coverage
      CI on push
```


## Results gallery

<table>
  <tr>
    <td align="center"><strong>Pytest panel</strong><br/><img src="./docs/test_results/pytest_panel.png" width="100%"/></td>
    <td align="center"><strong>Coverage donut</strong><br/><img src="./docs/test_results/coverage_donut.png" width="100%"/></td>
  </tr>
  <tr>
    <td align="center"><strong>Quality gates</strong><br/><img src="./docs/test_results/quality_gates.png" width="100%"/></td>
    <td align="center"><strong>Headline metrics</strong><br/><img src="./docs/test_results/metrics_card.png" width="100%"/></td>
  </tr>
</table>

### Result charts (6 distinct families, palette: *Trace Span*)

<table>
  <tr><td align="center"><strong>Cost Hist</strong><br/><img src="./results/figures/cost_hist.png" width="100%"/></td><td align="center"><strong>Duration Hist</strong><br/><img src="./results/figures/duration_hist.png" width="100%"/></td></tr>
  <tr><td align="center"><strong>Spans Per Kind</strong><br/><img src="./results/figures/spans_per_kind.png" width="100%"/></td><td align="center"><strong>Steps Cost</strong><br/><img src="./results/figures/steps_cost.png" width="100%"/></td></tr>
  <tr><td align="center"><strong>Success Pie</strong><br/><img src="./results/figures/success_pie.png" width="100%"/></td><td align="center"><strong>Tool Usage</strong><br/><img src="./results/figures/tool_usage.png" width="100%"/></td></tr>
</table>

