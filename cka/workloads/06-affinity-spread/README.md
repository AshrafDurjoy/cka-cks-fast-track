# 06. Spread replicas across nodes, prefer some nodes

Lab: kind-cka (2 workers)
Status: not run

## Scenario

In `cka-wl-06`, Deployment `cache` has 2 replicas that may end up on one node, so one node failure takes both. Make the replicas never share a node, and make them prefer nodes labelled `tier=cache` (label `cka-worker` with it). Troubleshooting 15 covered nodeSelector and taints; this is affinity.

```bash
cka/workloads/06-affinity-spread/setup.sh
```

## Solution

```bash
kubectl label node cka-worker tier=cache
kubectl -n cka-wl-06 edit deploy cache
```

Under `spec.template.spec`:

```yaml
affinity:
  nodeAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 50
        preference:
          matchExpressions:
            - key: tier
              operator: In
              values: ["cache"]
  podAntiAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      - labelSelector:
          matchLabels:
            app: cache
        topologyKey: kubernetes.io/hostname
```

```bash
kubectl -n cka-wl-06 get pods -l app=cache -o wide    # two different NODE values
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `nodeAffinity.required...` | Hard rule on node labels, a richer `nodeSelector` (In, NotIn, Exists, Gt) | Pending if no node matches |
| `nodeAffinity.preferred...` with `weight` | Soft rule; the scheduler scores matching nodes higher, 1 to 100 | Pods still run elsewhere if needed |
| `podAntiAffinity.required...` | Do not place this pod where pods matching `labelSelector` already run, within the same `topologyKey` | `get pods -o wide` |
| `topologyKey: kubernetes.io/hostname` | "Same place" means same node. `topology.kubernetes.io/zone` would mean same zone | `get nodes --show-labels` |
| `IgnoredDuringExecution` | Rules apply at scheduling only; running pods are not moved | Relabel and watch nothing move |

With required anti-affinity and 2 workers, a third replica stays Pending. `topologySpreadConstraints` with `maxSkew` is the softer, scalable way to spread.

## Break it and redo

```bash
cka/workloads/06-affinity-spread/reset.sh
cka/workloads/06-affinity-spread/setup.sh
cka/workloads/06-affinity-spread/verify.sh   # after your attempt
```

Variant: scale to 3, read the Pending reason, then replace the anti-affinity with a `topologySpreadConstraints` entry (`maxSkew: 1`, `whenUnsatisfiable: ScheduleAnyway`).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is multi-AZ thinking at pod level. Hostname anti-affinity is "not on the same instance"; zone spread is the same rule as spreading subnets and Auto Scaling groups across availability zones. Prefer, do not require, unless you also own the capacity to satisfy the rule.

## Sources

- Kubernetes docs pages on Deployments, probes, resource management, HPA, ConfigMaps and Secrets, affinity (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
