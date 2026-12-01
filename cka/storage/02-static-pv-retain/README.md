# 02. Reuse a Released PV that holds data (static PV, Retain)

Lab: kind-cka (hostPath on `cka-worker`; data lives inside the kind node container)
Status: not run

## Scenario

PersistentVolume `pv-logs` (static, `Retain`) was used by claim `logs`, which was then deleted. The PV is now `Released` and still has the data. Bind it to a new claim `logs2` in `cka-st-02`, mount it in pod `reader`, and show `/data/marker`. Do not delete the PV.

```bash
cka/storage/02-static-pv-retain/setup.sh
```

## Solution

```bash
kubectl get pv pv-logs                                   # STATUS Released, CLAIM cka-st-02/logs
kubectl get pv pv-logs -o yaml | grep -A6 claimRef       # still points at the deleted claim
kubectl patch pv pv-logs --type=json -p '[{"op":"remove","path":"/spec/claimRef"}]'
kubectl get pv pv-logs                                   # Available
kubectl -n cka-st-02 apply -f logs2-and-reader.yaml      # see solution.sh: storageClassName "", volumeName pv-logs
kubectl -n cka-st-02 exec reader -- cat /data/marker     # keep-me
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| Static PV | Created by hand, not by a provisioner. Cluster scoped | `get pv` |
| `persistentVolumeReclaimPolicy: Retain` | Deleting the claim leaves the PV and its data. Phase becomes `Released` | `get pv` STATUS |
| `spec.claimRef` | The binding. A Released PV keeps the old claimRef, so no new claim can bind until you remove it | `get pv -o yaml` |
| PVC `storageClassName: ""` | Means "no class, bind only to a PV with no class". Leaving the field out would pick the default class and provision a new empty disk | `get pvc` |
| PVC `volumeName` | Asks for one exact PV | Binding happens right away |
| PV `nodeAffinity` | Tells the scheduler which node holds the data. Required for hostPath and local volumes, or pods may land on a node without the data | `describe pv` |

Phases to know: `Available`, `Bound`, `Released`, `Failed`. `Released` with `Retain` means "an admin must decide". Never reuse a Released PV that held another team's data without wiping it.

## Break it and redo

```bash
cka/storage/02-static-pv-retain/reset.sh
cka/storage/02-static-pv-retain/setup.sh
cka/storage/02-static-pv-retain/verify.sh   # after your attempt
```

Variant: create `logs2` without `storageClassName: ""` and watch it bind to a brand-new dynamic volume instead. Read why the data is missing.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the "restore a retained EBS volume or snapshot into a new workload" runbook. `Retain` plus a backup policy is how you meet a data retention rule; clearing `claimRef` is the controlled hand-over step. Write it in the runbook with an owner and a data-wipe decision, the same way you would for re-attaching a volume to a different account's instance.

## Sources

- Kubernetes docs pages on StorageClasses, Persistent Volumes, Volumes and StatefulSets (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
