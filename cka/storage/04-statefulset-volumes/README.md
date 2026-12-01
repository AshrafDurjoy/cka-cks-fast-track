# 04. StatefulSet with a volume per replica

Lab: kind-cka
Status: not run

## Scenario

In `cka-st-04`, build a headless Service `db` and a StatefulSet `db` with 2 replicas. Each replica must get its own 1Gi volume `data` at `/data` and write its hostname to `/data/id`.

```bash
cka/storage/04-statefulset-volumes/setup.sh
```

## Solution

```bash
kubectl -n cka-st-04 apply -f db.yaml                  # see solution.sh
kubectl -n cka-st-04 rollout status statefulset/db
kubectl -n cka-st-04 get pods,pvc                      # db-0, db-1; data-db-0, data-db-1
kubectl -n cka-st-04 exec db-1 -- cat /data/id         # db-1
kubectl -n cka-st-04 delete pod db-1                   # comes back as db-1 on the same PVC
kubectl -n cka-st-04 exec db-1 -- cat /data/id         # still db-1
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `kind: StatefulSet` | Pods get stable names (`db-0`, `db-1`), start in order and keep their own storage | `get pods` |
| `serviceName` | The headless Service that gives each pod a DNS name: `db-0.db.cka-st-04.svc.cluster.local` | `nslookup` from a pod |
| Headless Service `clusterIP: None` | DNS returns pod IPs instead of one virtual IP | `get svc` |
| `volumeClaimTemplates` | One PVC per replica, named `<template>-<pod>`: `data-db-0` | `get pvc` |
| PVC lifetime | Scaling down or deleting the StatefulSet keeps the PVCs. `persistentVolumeClaimRetentionPolicy` can change that (not checked for exam version) | `get pvc` after scale down |
| `podManagementPolicy` | `OrderedReady` (default) or `Parallel` | `describe sts` |

A Deployment with one PVC shares the same disk across replicas, which breaks with ReadWriteOnce on different nodes. StatefulSets are the answer whenever each replica needs its own data.

## Break it and redo

```bash
cka/storage/04-statefulset-volumes/reset.sh
cka/storage/04-statefulset-volumes/setup.sh
cka/storage/04-statefulset-volumes/verify.sh   # after your attempt
```

Variant: scale to 3, then to 1, and list which PVCs remain. Then delete the StatefulSet and recreate it; the pods reattach to their old volumes.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Each replica owning its disk is the cluster version of one EBS volume per instance with a stable name, rather than a shared drive. Retained PVCs after a scale-down are orphaned volumes that keep billing: a cost-hygiene check (and the tag audit in `tools/python/tagaudit.py`) should find them.

## Sources

- Kubernetes docs pages on StorageClasses, Persistent Volumes, Volumes and StatefulSets (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
