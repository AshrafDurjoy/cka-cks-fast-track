# Workloads and scheduling scenarios (CKA, 15% of the exam)

Status: not run. Layout and rules: `docs/conventions.md`. These are build tasks: `verify.sh` fails until you have built what the task asks.

| # | Task | Plan day |
| --- | --- | --- |
| 01 | Zero-downtime rolling update, then roll back | 2 |
| 02 | Add readiness and liveness probes | 2 |
| 03 | Requests, limits and a ResourceQuota | 2, 6 |
| 04 | Horizontal Pod Autoscaler on CPU (metrics-server for real scaling) | 2 |
| 05 | ConfigMap as env, Secret as a file | 6 |
| 06 | Spread replicas with pod anti-affinity, prefer nodes with node affinity | 6 |
| 10 | Who dies: scheduler preemption, kubelet eviction and the OOM killer, with who_dies.py | 6 |

Related broken-state versions: `cka/troubleshooting/06` (crash), `07` (image pull), `09` (bad probe), `15` (taints).

```bash
S=cka/workloads/01-rollout-rollback
$S/setup.sh && $S/verify.sh    # FAIL until done
make drill S=$S                # timed attempt
$S/reset.sh
```
