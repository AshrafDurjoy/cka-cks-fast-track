# Rightsizing requests and limits (B88)

Status: unit and integration tested on made-up usage; never run on real metrics. Free on the M1. Facts marked "not checked" come from search snippets (pages not opened).

Requests decide what the scheduler reserves and what you pay for. Limits decide when the kernel throttles CPU or kills for memory. Most clusters get them wrong in the expensive direction: one 2026 report quoted in a snippet gives 8% average CPU use and 69% CPU overprovisioning across tens of thousands of clusters (cast.ai, not checked). Wrong in the other direction means throttling and OOM kills. This tool turns observed usage into a recommendation and says what is risky.

## Files

| File | What it does |
| --- | --- |
| `rightsize.py` | Reads a JSON list of per-container usage percentiles, current requests and limits. Recommends requests and a memory limit, lists findings (over-provisioned, OOM risk, throttling risk, spiky CPU, OOM-killed so the maximum understates the need, low confidence), and totals the fleet: cores and GiB freed, nodes that could go, and money if you give prices. |
| `fake/usage.json` | Four workloads: a wasteful API, a worker that was OOM killed, a spiky batch job on a 3 day window, and an already tuned service. |
| `tests/`, `acceptance.md` | The six test levels. |

## The policy, and where it comes from

| Rule | Why (snippets, not checked) |
| --- | --- |
| CPU request from p95 plus 10% | requests should follow normal use (zesty.co says p50 to p75); this input has no p75, so p95 is the cautious stand-in |
| Memory request = memory limit = observed maximum plus 20% | memory cannot be compressed; equal request and limit makes an OOM kill predictable (meteorops) |
| No CPU limit by default, `--cpu-limit multiple` for a limit of 2 times the larger of the observed maximum and the request | for latency-sensitive services a CPU limit causes CFS throttling (meteorops) |
| If the container was OOM killed at its limit, start from that limit, not the maximum | a killed container never shows its real peak |
| Fewer than 7 days of data means low confidence | you may have missed a weekly or monthly peak |

## Get the input (not run, queries from memory and not checked)

```text
cpu p95 over 14 days:  quantile_over_time(0.95, rate(container_cpu_usage_seconds_total{container!=""}[5m])[14d:5m])
memory maximum:        max_over_time(container_memory_working_set_bytes{container!=""}[14d])
OOM kills:             kube_pod_container_status_last_terminated_reason{reason="OOMKilled"}   (kube-state-metrics)
```

Use the working set for memory, as in `linux/deep/07-memory-accounting`. Export the percentiles per container into the JSON shape in `rightsize.py`.

## Use (not run)

```bash
python3 finops/rightsizing/rightsize.py usage.json --node-cpu 4 --node-memory-gib 16 --price-cpu-hour 0.03 --price-gib-hour 0.004
```

Prices are inputs you provide. The tool shows no money without them.

## Limits

- It is a recommender, not an autoscaler. Compare it with what the Vertical Pod Autoscaler would suggest (its percentile choices are not checked here).
- It does not know about startup spikes outside the window, batch peaks at month end, or a recent code change. The spiky and low-confidence findings are the only guards.
- A single-container view: sidecars and init containers need their own rows.
- Apply in a test namespace first, and prefer an in-place resize (lab `cka/workloads/09-in-place-resize-sidecar`) or a rollout behind a PodDisruptionBudget.
