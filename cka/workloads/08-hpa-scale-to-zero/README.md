# HPA scale to zero (Kubernetes v1.37, Beta) (backlog B50)

Lab: kind-cka on the M1 with kube-prometheus-stack (`observability/install.sh`) and prometheus-adapter. Free. Namespace `cka-wl-08`.
Status: not run. The feature facts below were checked against the Kubernetes v1.37 release blog, opened on 2026-12-01; adapter config and chart version are not checked.

## Scenario

A queue worker runs one replica all night with nothing to do. In v1.37 the HorizontalPodAutoscaler can scale to zero on a queue metric and bring pods back when work arrives. Switch the HPA from CPU to the queue depth and let it reach zero.

## Solution

```bash
helm upgrade --install prometheus-adapter prometheus-community/prometheus-adapter -n monitoring \
  -f cka/workloads/08-hpa-scale-to-zero/adapter-values.yaml
./setup.sh
kubectl get --raw "/apis/external.metrics.k8s.io/v1beta1/namespaces/cka-wl-08/queue_depth" | head -c 300
./solution.sh           # External metric queue_depth, minReplicas: 0
./verify.sh             # replicas 0, condition ScaledToZero=True
kubectl -n cka-wl-08 set env deploy/queue DEPTH=12   # work arrives: watch worker come back
```

## Explanation

| Fact (from the v1.37 release blog) | Meaning |
| --- | --- |
| Beta and enabled by default in v1.37 | No feature gate needed on a v1.37 cluster |
| `spec.minReplicas: 0` turns it on | The only API change you write |
| Only Object or External metrics | CPU and memory need running pods, so they cannot wake a workload from zero |
| Status condition `ScaledToZero=True` while held at zero | Lets the controller tell "scaled to zero by me" from "someone set replicas to 0"; set to False with reason `NotScaledToZero` after scaling up |

Exam angle: `kubectl autoscale` creates a CPU HPA; to use external metrics you write `autoscaling/v2` YAML. Know `kubectl get hpa -o yaml` and the `status.conditions` block.

KEDA (`ai-infra/vllm-at-scale`) also scales to zero and brings its own metric adapters; native HPA scale to zero now covers the simple case without KEDA.

## Break it and redo

1. Leave the metric as CPU and set `minReplicas: 0`: read the error or condition and explain why.
2. Scale worker to 0 by hand with `kubectl scale` and compare the HPA conditions with the HPA-driven zero.
3. Measure cold start: time from `DEPTH=12` to the first worker Ready.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same lever as scaling a queue-driven Auto Scaling group to zero at night: pay nothing while idle, and accept a cold start as the price.

## Sources

- Kubernetes v1.37 release blog "Garhwal" (kubernetes/website `content/en/blog/_posts/2026/kubernetes-v1-37-release/index.md`), section "Beta: HorizontalPodAutoscaler scale to zero": opened 2026-12-01, checked.
- prometheus-adapter chart docs (external rules): not opened, not checked.
