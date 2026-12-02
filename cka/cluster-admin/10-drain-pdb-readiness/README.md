# 10. Drain blocked by PodDisruptionBudgets

Lab: kind-cka (two workers). Status: unit and integration tested on fixtures; the cluster scripts are not run. Rules marked "from a snippet" come from upgrade guides found by search; the Kubernetes PDB docs page opened returned only navigation, so they are not checked against it.

## Scenario

In namespace `cka-adm-10`, Deployment `web` has 3 Ready replicas and two PodDisruptionBudgets. `kubectl drain` on the node that holds a web pod stalls. Fix the budgets so a drain can finish, and keep a budget that still protects `web`. Do not delete the Deployment.

```bash
cka/cluster-admin/10-drain-pdb-readiness/setup.sh
kubectl get nodes; kubectl -n cka-adm-10 get pods -o wide
kubectl drain <node> --ignore-daemonsets --delete-emptydir-data --timeout=30s   # stalls, then times out
kubectl uncordon <node>
```

## Find the cause

```bash
kubectl get pods,pdb -A -o json | python3 cka/cluster-admin/10-drain-pdb-readiness/pdb_check.py
kubectl -n cka-adm-10 get pdb          # ALLOWED DISRUPTIONS column
kubectl -n cka-adm-10 describe pdb web-a
```

Two faults:

1. `web-a` has `minAvailable: 3` and there are 3 replicas, so it allows 0 evictions.
2. `web-b` selects the same pods. A pod covered by more than one budget cannot be evicted through the eviction API (from a snippet).

## Fix

```bash
kubectl -n cka-adm-10 delete pdb web-b
kubectl -n cka-adm-10 patch pdb web-a --type=merge -p '{"spec":{"minAvailable":2}}'
cka/cluster-admin/10-drain-pdb-readiness/verify.sh
```

## Why it works

A budget says how many of the selected pods must stay Ready during voluntary disruptions such as a drain. `drain` asks the eviction API to remove each pod, and the API refuses when it would break a budget. With 3 pods and `minAvailable: 2`, one pod can go at a time. One budget per pod keeps the answer unambiguous.

## Also know

- A budget does not stop node pressure, a shutdown or a hardware failure, because those skip the eviction API (from a snippet).
- A pod that is not Ready counts against the budget, so one broken pod can stall a drain for the whole Deployment. `pdb_check.py` names it.
- Percent values round up (from memory, not checked).
- Karpenter and the cluster autoscaler also skip a node that holds a pod with `karpenter.sh/do-not-disrupt` (snippets) or a pod with no controller. `pdb_check.py` lists both as warnings. A NodePool budget (platform side) and a PDB (workload side) are separate controls: allowing disruption in one does not override the other (snippet).
- Managed upgrades (AKS, EKS) drain nodes the same way, so a bad budget stalls the upgrade. Run `pdb_check.py` before one.

## Checked against the installed kubectl

`tools/tests/test_cli_flags.py` confirms that `kubectl drain` in kubectl v1.33.3 has `--ignore-daemonsets`, `--delete-emptydir-data`, `--timeout` and `--dry-run`. It does not run a drain.
