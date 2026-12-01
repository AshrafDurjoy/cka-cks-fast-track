# 01. A StorageClass with dynamic provisioning

Lab: kind-cka
Status: not run

## Scenario

Create StorageClass `fast` that uses the cluster's default provisioner but keeps volumes after their claim is deleted (`Retain`), waits for a pod before provisioning, and allows expansion. It must not become the default class. Then claim 1Gi from it in `cka-st-01` and mount it in pod `writer`, which writes `hello` to `/data/hello`.

```bash
cka/storage/01-storageclass-dynamic/setup.sh
```

## Solution

```bash
kubectl get storageclass                                # standard (default), provisioner rancher.io/local-path on kind (not checked)
kubectl get storageclass standard -o yaml > fast.yaml   # copy, then edit:
#   metadata.name: fast, remove the is-default-class annotation
#   reclaimPolicy: Retain, volumeBindingMode: WaitForFirstConsumer, allowVolumeExpansion: true
kubectl apply -f fast.yaml
kubectl -n cka-st-01 apply -f pvc-and-pod.yaml          # see solution.sh
kubectl -n cka-st-01 get pvc data                       # Pending until writer is scheduled, then Bound
kubectl get pv                                          # RECLAIM POLICY Retain
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `provisioner` | Which driver creates volumes. On EKS it is `ebs.csi.aws.com` | `get sc` |
| `reclaimPolicy` | What happens to the PV when its PVC is deleted. `Delete` removes the disk; `Retain` keeps it, PV goes `Released` | `get pv` |
| `volumeBindingMode: WaitForFirstConsumer` | Provision only once a pod needs it, on that pod's node or zone. `Immediate` may create a disk in a zone the pod cannot reach | PVC Pending with "waiting for first consumer" |
| `allowVolumeExpansion` | Lets you raise `spec.resources.requests.storage` on a PVC. The driver must support it (not checked for local-path) | `kubectl explain sc.allowVolumeExpansion` |
| `is-default-class` annotation | Used by PVCs that name no class. Two defaults is a bug | `get sc` shows `(default)` |
| `parameters` | Driver-specific settings, for example EBS `type: gp3`, `encrypted: "true"` | driver docs |

StorageClass, PV and the provisioner are cluster scoped. PVCs are namespaced. Exam tip: `kubectl get sc <default> -o yaml` is the fastest template.

## Break it and redo

```bash
cka/storage/01-storageclass-dynamic/reset.sh
cka/storage/01-storageclass-dynamic/setup.sh
cka/storage/01-storageclass-dynamic/verify.sh   # after your attempt
```

Variant: delete the PVC and watch the PV go `Released` instead of disappearing. Then repeat with a `Delete` class and compare.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

On EKS, the StorageClass is where landing-zone policy meets the cluster: `encrypted: "true"` with a customer-managed KMS key, a gp3 volume type, `WaitForFirstConsumer` so the disk lands in the pod's AZ, and `Retain` for anything a backup policy must protect. An SCP or config rule that denies unencrypted EBS will make a careless class fail here.

## Sources

- Kubernetes docs pages on StorageClasses, Persistent Volumes, Volumes and StatefulSets (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
