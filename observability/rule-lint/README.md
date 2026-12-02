# Alert rule lint (B91)

A small checker for Prometheus alert rules. It finds mistakes that parse fine but make an alert silent, noisy or stuck. It reads YAML only. It does not run PromQL and does not replace `promtool check rules`.

Status: unit, integration, functional and performance levels ran offline on the work Mac. The end-to-end level against a cluster is not run.

## Run it

```bash
python3 observability/rule-lint/rule_lint.py observability/rules/*.yaml
kubectl get prometheusrules -A -o yaml | python3 observability/rule-lint/rule_lint.py /dev/stdin   # not run
```

Exit codes: 0 clean, 1 an error (or any finding with `--strict`), 2 bad usage or an unreadable file.

## The checks, in plain words

| Code | Level | What it catches |
| --- | --- | --- |
| counter-raw | error | A `_total` counter with no `rate()` or `increase()`. It only ever grows, so `> 3` is true forever. |
| stale-reason | error | `last_terminated_reason` alone. The reason stays set after the restart, so the alert keeps firing. Join it with `increase(...restarts_total[..]) > 0`. |
| no-for / bad-for | warn / error | No `for`, or `for: 0s`: one bad scrape pages someone. |
| short-range | warn | A range under 2 minutes. `rate()` needs two samples. This assumes a 30 second scrape, which was not measured. |
| phase-no-owner | warn | `kube_pod_status_phase` with no `kube_pod_owner` join. Finished Job pods count too. |
| divide-no-guard | warn | A division where the bottom can be 0, giving NaN or +Inf. |
| no-severity, no-summary, no-runbook, duplicate-alert | warn | Routing and on-call basics. |

The first two come from a real discussion: a pull request on the kubernetes-mixin repo noted that an alert matching only the pod label fires whenever any container restarts, even when the old OOM reason was long ago. That was read as a search snippet, the page was not opened. The mixin's own restart alert uses `rate(kube_pod_container_status_restarts_total[15m]) * 60 * 5 > 0` with `for: 15m`, also from a snippet.

## What it found in this repo (real run, 2026-12-01)

`observability/rules/*.yaml`: 0 errors, 2 warnings. `SeriesGrowthFast` and `GPUMemoryNearlyFull` divide with no zero guard. Both denominators are almost never 0 in practice, so the rules were left as they are. The warning is a prompt to decide, not an order.

## Try it

1. Run it on `fake/bad.yaml`. Match each finding to the alert that caused it.
2. Fix `bad.yaml` until it passes. Compare with `fake/good.yaml`.
3. Write a rule that fires on a crash loop. Lint it before you load it.

## Limits

- Pattern checks on text. A metric that is a counter but does not end in `_total` is not seen.
- Not run against a live Prometheus.
- Cloud Foundation tie-back: the same checks belong in a pull request job for any shared rules repo.
