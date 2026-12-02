# Observability

Status: not run. Plan day 5 (and day 19 for SLOs, backlog B11). Roadmap M05.

| Path | What |
| --- | --- |
| `install.sh`, `uninstall.sh`, `values-kind.yaml`, `versions.env` | kube-prometheus-stack on kind. Set `KPS_CHART_VERSION` before installing |
| `rules/workload-health.yaml` | PodRestartingOften, DeploymentReplicasMismatch |
| `rules/gpu-health.yaml` | GPUIdle, GPUMemoryNearlyFull, GPUXidErrors (DCGM exporter, GPU sessions only) |
| `tests/test_rules.py` | Unit tests for every rule file. `python3 -m unittest discover -s observability/tests -t .` (needs PyYAML) |
| `01-alert-fire-and-fix/` | Lesson: watch an alert fire, capture it, fix the cause |
| `runbooks/` | One runbook per alert family |
| `gpu-metrics.md` | GPU metric names and interview points |

Order on day 5:
1. Set the chart version, run `install.sh`, port-forward Prometheus and Grafana.
2. Run the lesson in `01-alert-fire-and-fix/`.
3. Write one new rule from a blank file, run the tests, apply it.

Grafana's password in `values-kind.yaml` is a local-only placeholder. Never expose Grafana or Prometheus beyond a port-forward.

- `rule-lint/` (B91): checks alert rule files for patterns that parse but misfire. Offline. Run it before you load rules.
