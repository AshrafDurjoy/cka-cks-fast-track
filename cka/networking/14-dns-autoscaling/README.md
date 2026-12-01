# 14. DNS autoscaling: how many CoreDNS pods the cluster asks for

Lab: none needed for the tool. The optional cluster step (`tests/e2e.sh`) needs a cluster that has the `coredns-autoscaler` ConfigMap, such as AKS. A plain kind cluster may not have one (from memory, not checked).

Status: not run

What ran: unit, integration, functional and performance levels ran offline on the work Mac. The autoscaler itself was never run. The linear formula and the ladder format were read on the AKS CoreDNS autoscaling page (opened). Everything marked "not checked" is from memory.

CoreDNS gets more queries as a cluster grows. A fixed two pods works for a small cluster and fails for a big one. The cluster proportional autoscaler sets the pod count from the number of nodes and cores. It does not look at DNS load at all.

## The two modes (AKS page, opened)

| Mode | How it decides |
| --- | --- |
| linear | `replicas = max(ceil(cores / coresPerReplica), ceil(nodes / nodesPerReplica))`, kept inside min and max |
| ladder | two step tables, `coresToReplicas` and `nodesToReplicas`, each a list of `[threshold, replicas]`; the larger answer wins |

The page recommends at least two CoreDNS replicas. It also warns that more pods will not fix out-of-memory errors if the nodes have no free memory: look at requests, limits and node memory first.

## Files

| File | What it does |
| --- | --- |
| `dns_scale.py` | Reads the ConfigMap, lints it, and prints replicas for a list of cluster sizes. |
| `fake/aks-ladder.yaml` | The example ConfigMap from the AKS page. |
| `fake/linear.yaml`, `fake/bad.yaml` | A linear example, and a file with three mistakes on purpose. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use

```bash
python3 cka/networking/14-dns-autoscaling/dns_scale.py cka/networking/14-dns-autoscaling/fake/aks-ladder.yaml --nodes 1,10,100 --cores-per-node 4
# a live cluster (not run):
kubectl -n kube-system get configmap coredns-autoscaler -o yaml > cpa.yaml
python3 cka/networking/14-dns-autoscaling/dns_scale.py cpa.yaml --nodes 10,50,200
```

## Scenario

Your cluster grew from 20 to 150 nodes. DNS lookups time out at busy hours. CoreDNS still runs 2 pods. You must find out what the autoscaler is set to and what it will ask for at 150 nodes.

## Solution

1. Read the ConfigMap and run the tool with `--nodes 20,150`.
2. If the answer at 150 is still low, change `nodesPerReplica` (linear) or add a step (ladder), and run the tool again before you apply anything.
3. Check pod memory first: more pods do not help a node with no free memory.
4. Apply the change and watch `kubectl -n kube-system get deployment coredns` (not run).

## Explanation

The autoscaler counts nodes and cores. It never reads query rates or latency. That makes it simple and predictable, and it means a small cluster with heavy DNS traffic gets too few pods. For that case look at node-local DNS caching or the `ndots` cost in lab 13.

## Break it and redo

Run the tool on `fake/bad.yaml`. A typo (`nodePerReplica`) is ignored as an unknown key, and `max` below `min` caps the count at 2 for every size, so the table shows 2 at 500 nodes. Fix the file until the tool passes.

## Timed results

Not measured. Target for read, edit and check: under 5 minutes.

## Cloud Foundation tie-back

Managed Kubernetes services often set their own scaling for DNS and may hide the ConfigMap. Find out who owns it before you promise a change.

## Limits

- It predicts from the ConfigMap only. The real autoscaler, node counts that include or exclude unschedulable nodes, and the first-step rule of the ladder were not checked.
- The key names `min`, `max`, `preventSinglePointFailure` and `includeUnschedulableNodes` are from memory.
- No query rate is modelled. The tool never says how much DNS traffic one pod can take.
