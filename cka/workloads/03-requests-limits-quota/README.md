# 03. Requests, limits and a ResourceQuota

Lab: kind-cka
Status: not run

## Scenario

In `cka-wl-03`, Deployment `shop` shows `0/2` and no pods exist. The namespace has a ResourceQuota `team-quota`. Get 2 replicas running without changing the quota.

```bash
cka/workloads/03-requests-limits-quota/setup.sh
```

## Solution

```bash
kubectl -n cka-wl-03 get deploy,rs,pods                 # deploy 0/2, rs 0 current, no pods
kubectl -n cka-wl-03 describe rs -l app=shop | tail     # forbidden: failed quota: team-quota: must specify limits.cpu...
kubectl -n cka-wl-03 describe resourcequota team-quota
kubectl -n cka-wl-03 set resources deploy/shop --requests=cpu=100m,memory=64Mi --limits=cpu=200m,memory=128Mi
kubectl -n cka-wl-03 rollout status deploy/shop
kubectl -n cka-wl-03 describe resourcequota team-quota  # Used: 200m/500m, 400m/1 ...
```

## Explanation

| Object or field | What it does | How to check |
| --- | --- | --- |
| `resources.requests` | What the scheduler reserves on a node. Also what the quota counts | `describe node` Allocated resources |
| `resources.limits` | Hard cap. CPU over the limit is throttled; memory over the limit is OOMKilled (exit 137) | `describe pod` Last State |
| ResourceQuota `requests.*`, `limits.*` | Caps the namespace total. Once set, every new pod must declare those values or it is rejected | `describe resourcequota` |
| Where the error shows | The ReplicaSet creates pods, so the "forbidden" event is on the ReplicaSet, not the Deployment | `describe rs` |
| LimitRange | Gives default requests and limits to pods that set none. The other fix here, if allowed | `describe limitrange` |
| QoS class | Guaranteed (requests equal limits), Burstable, BestEffort (none). Decides eviction order | `get pod -o jsonpath='{.status.qosClass}'` |

Maths for this quota: 2 replicas at 100m request use 200m of 500m; at 200m limit use 400m of 1 CPU. Leave room for a rolling update surge pod.

## Break it and redo

```bash
cka/workloads/03-requests-limits-quota/reset.sh
cka/workloads/03-requests-limits-quota/setup.sh
cka/workloads/03-requests-limits-quota/verify.sh   # after your attempt
```

Variant: solve it with a LimitRange that sets defaults instead of editing the Deployment, then scale `shop` to 4 and read which quota line stops it.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

ResourceQuota is the namespace version of service quotas and budgets per account: a team gets a box, and every workload must say what it uses. In a multi-tenant cluster this is the chargeback basis, the same way cost-allocation tags are in a landing zone. Requests are the bill; limits are the circuit breaker.

## Sources

- Kubernetes docs pages on Deployments, probes, resource management, HPA, ConfigMaps and Secrets, affinity (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
