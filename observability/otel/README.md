# OpenTelemetry tracing and the cardinality budget

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes (kind, Helm charts, Python stdlib). Namespace: `otel`.

## Why

AI infrastructure and SRE ads ask for traces across services and for keeping metrics affordable. Two skills: follow one request through the gateway to the backend that failed, and explain why one bad label can multiply a metrics bill.

## Steps

1. **Cardinality by hand.** Run `python3 -m tools.python.cardinality method=5 code=6 route=40 request_id=100000 --budget 2000`. Worst case is the product of label value counts: 120 million series, or 1,200 without request_id. IDs belong on traces and logs, never metric labels.
2. **Read the Collector config.** `collector-values.yaml`: memory_limiter first, k8sattributes to add pod and namespace, ID attributes deleted from metrics only, health-check spans filtered, batch last.
3. **Install.** Pin `OTEL_COLLECTOR_CHART_VERSION` and `TEMPO_CHART_VERSION` in `observability/versions.env`, then `observability/otel/install.sh`. Run `tests/functional.sh` to prove a span reaches Tempo.
4. **Trace the gateway.** Run `ai-infra/llm-gateway/server.py` with `OTLP_URL` set; each backend attempt is a span in one trace (`tests/e2e.sh`). The exporter (`otlp.py`) is stdlib only and drops spans rather than slow requests.
5. **Alert on growth.** `observability/rules/cardinality.yaml` has a recording rule without high-cardinality labels and two alerts: 20% growth in an hour, and a 1.5M head-series budget.
6. **Explain it.** Do acceptance item 4 out loud.

## Cloud Foundation tie-back

Landing zone logging has the same trade-off: CloudTrail and VPC flow logs to a central account, filtered and partitioned so the bill and the query time stay sane. Pruning at the Collector is the same move as filtering at the subscription before the log archive.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- OpenTelemetry docs (opentelemetry.io: Kubernetes components, transforming telemetry): snippets in sweep cycle 27, not opened.
- k8sattributes per-replica cache behaviour: dash0.com guide snippet, not opened.
- OTLP JSON field names, chart keys, Tempo API paths and the collector image tag: from memory, not checked.
