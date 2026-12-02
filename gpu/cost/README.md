# GPU cost, waste and chargeback (Phase 1, roadmap M23)

Lab: cluster with kube-prometheus-stack and the DCGM exporter (GPU sessions)
Status: not run


**Free M1 path:** see `docs/m1-free-path.md` (row for this lesson). Do the free path first, then spend only to confirm what it cannot show.

## Scenario

Leadership asks which teams spend the GPU budget and how much of it is wasted. Produce per-team GPU-hours, average utilisation, a cost figure, and an alert when GPUs sit requested but idle.

## Solution

```bash
kubectl apply -f gpu/cost/gpu-cost-rules.yaml
python3 -m tools.python.promq --query 'namespace:gpu_requested:sum'
python3 -m tools.python.promq --query 'namespace:gpu_utilisation:avg'
python3 -m tools.python.promq --query 'namespace:gpu_hours:increase1d'
```

Cost per team per day = `namespace:gpu_hours:increase1d` x hourly price per GPU (instance price / GPUs per instance, from the AWS pricing page). Write it as a weekly table:

| Week | Team (namespace) | GPU-hours | Avg utilisation | Cost | Idle GPU-hours |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## Explanation

| Rule | Meaning | Caveat |
| --- | --- | --- |
| `namespace:gpu_requested:sum` | GPUs each team holds right now | Requested, not used |
| `namespace:gpu_utilisation:avg` | How busy those GPUs are | `GPU_UTIL` only says a kernel ran, not how efficiently |
| `namespace:gpu_hours:increase1d` | Rough GPU-hours per day | An approximation from averaged samples; reconcile with the bill |
| `GPURequestedButIdle` | Held but under 5% for 2 hours | Info level: a cost signal, not a page |

The two levers this reveals: give back idle GPUs (scale to zero, Kueue quotas) and pack more work per GPU (batching, time-slicing, MIG).

## Break it and redo

1. Run a pod that requests a GPU and sleeps; wait for the alert.
2. Compare one week's GPU-hours from Prometheus with Cost Explorer for the GPU node group (tagged `CostCentre`). Explain the gap.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is cost allocation tags and showback, one layer down: the account bill says the GPU node group cost X, these rules split X across teams by what they held. Combined with the cost-tag guardrail, every GPU hour has an owner.

## Sources

- `NVIDIA/dcgm-exporter` docs, kube-state-metrics metric docs (`docs/enterprise-patterns.md`): not opened this cycle, not checked.

## Buying mix: how many GPUs to commit to (B63)

Free on M1: yes (Python only). Run `python3 gpu/cost/commit.py gpu/cost/fake-demand.json --committed 1.5 --on-demand 4.0 --spot 1.2 --spot-share 0.3 --memo /tmp/memo.md`. It prints the break-even utilisation, the cheapest commitment for the hourly demand, and the regret if on-demand prices fall; `--memo` fills `capacity-memo.md`. Size to the used series from `usage_to_demand.py` (fed by the B60 idle export), not to allocation. Design walk-through: `design/22-gpu-buying.md`. Tests and the six-level map: `commit-acceptance.md`.

Cloud Foundation tie-back: Savings Plans and Reserved Instances in a landing zone follow the same rule: commit to the steady baseline you actually use, cover peaks on demand, and review before renewal.

Sources for this section: GKE flex-start (snippet, sweep 52), State of FinOps 2026 and the cost-per-million-tokens formula (snippets, sweep 54); prices are assumptions, not checked.
