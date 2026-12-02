# Acceptance and test map: B53 OpenTelemetry and cardinality

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Cardinality maths (6), Collector values (5), gateway spans and OTLP payload (6) | `python3 -m unittest tools.python.tests.test_cardinality`, `observability/otel/tests/test_collector.py`, `test_tracing.py` | Build laptop | Pass |
| Integration | Gateway server, exporter and fake collector on 127.0.0.1; CLI; YAML | `observability/otel/tests/integration.sh` | Build laptop | Pass |
| Functional | An OTLP span sent to the Collector is stored in Tempo | `observability/otel/tests/functional.sh` | M1 (kind) | Not run |
| End to end | A gateway request with a dead backend shows up as a failed span in Tempo | `observability/otel/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 100,000 label samples counted under 1 s; gateway p95 overhead stays under the B44 threshold with tracing off | `test_cardinality.py`, `ai-infra/llm-gateway/tests/test_perf.py` | Build laptop | Pass (4.7 ms) |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a metric with labels method, code, route and request_id | you estimate series | you say worst case is the product and drop request_id to traces | `python3 -m tools.python.cardinality method=5 code=6 route=40 request_id=100000 --budget 2000` |
| 2 | the gateway with OTLP_URL set | one request falls back from a dead backend | two spans, one trace, the first marked error | `test_tracing.py` |
| 3 | Prometheus head series jumps 30% in an hour | the rules are loaded | SeriesGrowthFast fires and its runbook points here | `promtool test rules` (write the test on the M1) |
| 4 | an interviewer asks "your Prometheus bill tripled, what do you do?" | you answer in 3 minutes | top series by metric, find the exploding label, relabel or drop at the Collector, recording rules, move IDs to traces | spoken |
