# 01. Make an alert fire, then fix the cause

Lab: kind-cka with `observability/install.sh` applied
Status: not run

## Scenario

Plan day 5. A Deployment `flaky` in `obs-01` crashes every 20 seconds. Watch the `PodRestartingOften` alert fire in Prometheus, save the proof, find the cause from the alert and the logs, and fix it. Observability is in 12 of the 20 counted ads (`docs/ad-count-2026-12.md`).

```bash
observability/install.sh                       # once; set KPS_CHART_VERSION first
observability/01-alert-fire-and-fix/setup.sh
```

## Solution

```bash
kubectl --context kind-cka -n monitoring port-forward svc/kps-kube-prometheus-stack-prometheus 9090 &
python3 -m tools.python.promq --query 'increase(kube_pod_container_status_restarts_total{namespace="obs-01"}[10m])'
python3 -m tools.python.promq --alerts                       # PodRestartingOften, after a few minutes
python3 -m tools.python.promq --alerts > observability/01-alert-fire-and-fix/alert-fired.txt
kubectl -n obs-01 logs deploy/flaky --previous               # fatal: lost connection to queue
kubectl -n obs-01 patch deploy flaky --type=json \
  -p '[{"op":"replace","path":"/spec/template/spec/containers/0/command","value":["sh","-c","echo up; while true; do sleep 30; done"]}]'
observability/01-alert-fire-and-fix/verify.sh
```

Open Grafana too (`port-forward svc/kps-grafana 3000:80`) and find the "Kubernetes / Compute Resources / Pod" dashboard for `obs-01` (dashboard name not checked).

## Explanation

| Part | What it does | How to check |
| --- | --- | --- |
| kube-state-metrics | Turns Kubernetes objects into metrics, for example `kube_pod_container_status_restarts_total` | Query it in Prometheus |
| `increase(x[10m]) > 3` | How much a counter grew in 10 minutes. Counters only go up; `increase` handles resets | Graph tab |
| `for: 2m` | The condition must hold for 2 minutes before the alert fires. States: inactive, pending, firing | `/api/v1/alerts` shows `state` |
| `labels.severity` | Routes the alert in Alertmanager (page versus ticket) | Alertmanager UI |
| `annotations.summary`, `runbook` | What a human reads at 3am. Every alert should link a runbook | `observability/runbooks/` |
| PrometheusRule (CRD) | How the Prometheus Operator loads rules from Kubernetes objects | `kubectl -n monitoring get prometheusrule` |
| `ruleSelectorNilUsesHelmValues: false` | Lets the operator load rules that do not carry the Helm release label (not checked) | Rule visible on the Prometheus Rules page |

Good alerts are about symptoms users feel (errors, latency, saturation), with a runbook. A restart alert is a cause, so it is a ticket, not a page.

## Break it and redo

```bash
observability/01-alert-fire-and-fix/reset.sh
observability/01-alert-fire-and-fix/setup.sh
observability/01-alert-fire-and-fix/verify.sh   # after your attempt
```

Variant: write a new rule from a blank file that fires when a Deployment has fewer available replicas than desired for 5 minutes, add it to `observability/rules/`, run `python3 -m unittest discover -s observability/tests -t .`, apply it, and make it fire by setting an image that does not exist.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same shape as a CloudWatch alarm on an EC2 status check or a Lambda error count, routed through SNS to on-call with a runbook link. In a landing zone the platform team owns the baseline alarms every account gets; the cluster version is a shared PrometheusRule set every namespace inherits.

## Sources

- `prometheus-community/helm-charts` (kube-prometheus-stack values) and the Prometheus Operator PrometheusRule docs, per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
