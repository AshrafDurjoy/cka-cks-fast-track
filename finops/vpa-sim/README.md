# B95: VPA recommendation simulator

## What and why
The Vertical Pod Autoscaler (VPA) sets pod requests from past use. This tool models how it picks the numbers, so you can predict a recommendation and explain it in an interview.

## Model (read from kubernetes/autoscaler master on 2026-12-01, a snapshot, not checked again)
- Target is the p90 of usage, lower bound p50, upper bound p95.
- A 15% safety margin is added.
- Minimum per pod: 25 millicores and 250 MB, shared across containers.
- CPU samples decay with a 24 hour half-life. Memory uses the peak of each 24 hour interval, 8 kept.
- Upper bound is multiplied by 1 + 1/confidence, so it is wide with little history.
- After an OOM the sample is max(max(request, peak) + 100MiB, 1.2 x max(request, peak)).

## Not modelled
Histogram buckets (5% growth), so percentiles here are exact. Update policy, eviction and `minAllowed`/`maxAllowed`. Not compared with a running VPA.

## Run
```
python3 vpa_sim.py fixtures/steady.json
python3 -m unittest discover -s tests
bash tests/integration.sh
```

## Test levels
| Level | Status |
| --- | --- |
| Unit (16) | passes here |
| Integration | script written, run here |
| Performance (100,000 samples under 2 s) | passes here |
| Functional, end-to-end | not written: need a cluster with VPA (not run) |
| Acceptance | `acceptance.md` |
