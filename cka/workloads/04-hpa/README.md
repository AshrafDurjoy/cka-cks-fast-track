# 04. Horizontal Pod Autoscaler on CPU

Lab: kind-cka (metrics-server needed to see real scaling)
Status: not run

## Scenario

In `cka-wl-04`, Deployment `cpu-app` has a CPU request of 100m. Create an HPA named `cpu-app` that keeps average CPU at 50%, between 1 and 5 replicas. Workload autoscaling is in the CKA curriculum (verified 2026-12-01).

```bash
cka/workloads/04-hpa/setup.sh
```

## Solution

```bash
kubectl -n cka-wl-04 autoscale deploy cpu-app --min=1 --max=5 --cpu-percent=50
kubectl -n cka-wl-04 get hpa cpu-app            # TARGETS <unknown>/50% until metrics-server runs
```

The same as YAML (`autoscaling/v2`):

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: cpu-app
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: cpu-app
  minReplicas: 1
  maxReplicas: 5
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 50
```

See it scale (needs metrics-server; on kind it usually needs the `--kubelet-insecure-tls` flag, not checked):

```bash
kubectl -n cka-wl-04 expose deploy cpu-app --port 80
kubectl -n cka-wl-04 run load --image=busybox:1.36.1 --restart=Never -- sh -c 'while true; do wget -qO- http://cpu-app >/dev/null; done'
kubectl -n cka-wl-04 get hpa cpu-app -w
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `scaleTargetRef` | What to scale: a Deployment, StatefulSet or anything with a scale subresource | `describe hpa` |
| `averageUtilization: 50` | Percent of the **request**, not the limit. No request means no number | `get hpa` TARGETS |
| `min/maxReplicas` | Floor and ceiling | `describe hpa` |
| metrics-server | Serves the `metrics.k8s.io` API the HPA reads. Without it, TARGETS stays `<unknown>` | `kubectl top pods` |
| Formula | desired = ceil(current replicas x current / target) | `describe hpa` events |
| `behavior` | Tunes scale-up and scale-down speed, for example a slow scale-down window | `kubectl explain hpa.spec.behavior` |

## Break it and redo

```bash
cka/workloads/04-hpa/reset.sh
cka/workloads/04-hpa/setup.sh
cka/workloads/04-hpa/verify.sh   # after your attempt
```

Variant: write the YAML from memory with a memory metric added, and a `behavior.scaleDown.stabilizationWindowSeconds` of 300.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same idea as a target-tracking scaling policy on an Auto Scaling group: pick one metric, set the target, set min and max as cost and safety rails. For model serving the CPU metric is usually wrong; queue depth or in-flight requests through KEDA is the GPU-era equivalent (roadmap M22).

## Sources

- Kubernetes docs pages on Deployments, probes, resource management, HPA, ConfigMaps and Secrets, affinity (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
