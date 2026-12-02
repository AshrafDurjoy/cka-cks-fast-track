# 11. HPA flapping: see the algorithm, then fix it with a window

Status: unit and integration tested on made-up load; never compared with a real HPA. Facts marked "not checked" come from search snippets or memory.

An HPA that "flaps" between 4 and 12 replicas is usually doing what its algorithm says with the inputs it was given (kindatechnical snippet). The algorithm, from a snippet (meteorops): every 15 seconds compute `ceil(currentReplicas * currentMetric / target)` and stay between min and max. When the load wobbles around the target, replicas follow it up and down. A stabilization window makes the HPA look at earlier recommendations before it scales down.

## Files

| File | What it does |
| --- | --- |
| `hpa_sim.py` | Simulates the HPA step by step: the formula, a tolerance, stabilization windows, scaling policies (pods or percent per period, select policy) and min/max. Counts flaps (direction reversals) and replica-hours. `report` compares scale-down windows of 0, 120 and 300 seconds. |
| `tests/`, `acceptance.md` | The offline test levels. There is no cluster-level test: lab `cka/workloads/04-hpa` is the real one. |

## Use (not run)

```bash
python3 cka/workloads/11-hpa-flapping/hpa_sim.py oscillate      # demand alternates between 2.4 and 1.0 cores every minute
python3 cka/workloads/11-hpa-flapping/hpa_sim.py step
python3 cka/workloads/11-hpa-flapping/hpa_sim.py ramp --max 10
```

## What the simulator shows (target 60% of a 0.5 core request, 30 minutes)

| Load | Scale-down window | Scale events | Flaps | Replica-hours |
| --- | --- | --- | --- | --- |
| oscillating every minute | 0 s | 31 | 29 | 3.0 |
| oscillating every minute | 300 s | 2 | 0 | 4.0 |
| a step down after 5 minutes | 300 s | 3 | 1 | 2.0 |

The window removed the flapping and cost one extra replica-hour in half an hour: that is the trade. Scale up fast, scale down slowly. Real sizes also depend on how long pods take to start, which the model ignores.

## The HPA fields to know

| Field | What it does | How to check |
| --- | --- | --- |
| `spec.behavior.scaleDown.stabilizationWindowSeconds` | scale down only to the highest recommendation seen in this window (default 300, from memory, not checked) | `kubectl explain hpa.spec.behavior` |
| `spec.behavior.scaleUp.policies` | at most N pods or P percent per period | same |
| `selectPolicy` | Max, Min or Disabled across the policies | same |
| tolerance | no change when the metric is within about 10% of the target (cluster setting, from memory) | kube-controller-manager flags |

## When the HPA does nothing instead

One snippet (dev.to) lists the four usual causes: the metrics pipeline is broken, the pods have no CPU request, the target is mathematically unreachable, or the behavior settings are throttling the decision. The simulator refuses a zero CPU request for that reason. Check `kubectl describe hpa` conditions first.

## Limits

- No pod start-up time, readiness delay, metric lag or noise. Real HPAs react later than this model.
- CPU utilisation only. Custom and external metrics follow the same formula but need their own pipeline.
- The tool tests the controller's logic, not your workload. Use `kubectl get hpa -w` and the events on a real cluster before you trust a setting.
