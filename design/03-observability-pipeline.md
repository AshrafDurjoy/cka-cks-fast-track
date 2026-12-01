# Design 03: an observability pipeline for metrics, logs and traces

Status: not run. 40-minute spoken design (plan day 27). Numbers are invented for practice.

## 0-5 min: requirements

- 30 clusters, 3,000 nodes, 20,000 pods (assumed).
- Metrics: alerting within 1 minute, 13 months of history at lower resolution.
- Logs: 2 TB a day, searchable for 14 days, archived for 1 year.
- Traces: sampled, for the top services.
- Each team sees its own data; the platform sees everything; cost per team visible.

## 5-12 min: numbers

| Item | Working |
| --- | --- |
| Active series | 20,000 pods x 500 series (assumed) = 10 million series |
| Samples per second | 10M series / 30 s scrape interval = about 333,000 samples/s |
| Log ingest | 2 TB/day / 86,400 s = about 23 MB/s average, plan for 3x peaks |
| Cardinality risk | One label with user IDs can multiply series by 1,000 |

## 12-25 min: design

```text
per cluster: Prometheus (or agent mode) scrapes -> remote write -> central long-term store (Thanos, Mimir or a managed service)
per node: log agent (Fluent Bit) -> buffer (Kafka or a managed stream) -> log store (hot 14 days) -> object storage archive (1 year)
apps: OpenTelemetry SDK -> OTel Collector (tail sampling) -> trace store
central: Grafana with per-team folders; Alertmanager with routing by team label; SLO rules generated from specs
```

| Decision | Choice | Why |
| --- | --- | --- |
| Local Prometheus per cluster | Alert locally | Alerts keep working if the central store is down |
| Long-term store | Object-storage backed, downsampled | 13 months is cheap only at lower resolution |
| Log buffer | Stream in front of the store | Survives store outages and spikes |
| Multi-tenancy | Tenant ID from the namespace or team label | Teams see their own data, cost by tenant |
| Cardinality control | Relabel rules, limits per tenant, review new metrics | The most common way these systems fall over |
| Alert routing | Labels `team` and `severity` route to the right pager | Alerts reach an owner, not a shared channel |

## 25-33 min: failure modes

| Failure | Mitigation |
| --- | --- |
| Central store outage | Local alerting continues; remote write buffers and replays |
| Cardinality explosion from one team | Per-tenant series limits, alert on series growth |
| Log spike fills disks | Buffer with back-pressure, drop debug logs first, quotas per tenant |
| Alertmanager down | Run it as a cluster; dead-man's-switch alert from outside |

## 33-38 min: trade-offs

- Self-hosted (control, cost at scale) versus managed (less to run, price per series).
- Sampling traces cuts cost but can hide rare errors; tail-sample on errors and latency.
- Retention versus cost: keep raw data short, aggregates long.

## 38-40 min: first steps

1. Local Prometheus and Alertmanager per cluster with SLO alerts for the top services.
2. Central long-term metrics, then logs, then traces.
3. Cost per tenant and cardinality limits before onboarding everyone.

## Sources

- Prometheus docs (remote write, recording rules), Thanos and Grafana Mimir docs, OpenTelemetry Collector docs, Google SRE Workbook (`docs/enterprise-patterns.md`): not opened this cycle, not checked.
