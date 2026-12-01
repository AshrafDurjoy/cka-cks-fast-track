# 14. PVC stuck in Pending

Lab: kind-cka
Status: not run

## Scenario

In `cka-ts-14`, pod `app` and its claim `data` are both Pending. Get the pod Running with its volume mounted. You may delete and recreate objects. The starting manifest is `app.yaml` in this folder.

```bash
cka/troubleshooting/14-pvc-pending/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-14 get pvc,pod                    # both Pending
kubectl -n cka-ts-14 describe pvc data | tail       # storageclass.storage.k8s.io "fast-ssd" not found
kubectl get storageclass                            # kind ships "standard (default)"
kubectl -n cka-ts-14 get pod app -o yaml > app-saved.yaml   # save before deleting
kubectl -n cka-ts-14 delete pod app
kubectl -n cka-ts-14 delete pvc data
# edit storageClassName to standard in the saved PVC manifest, then
kubectl -n cka-ts-14 apply -f <fixed manifest>
kubectl -n cka-ts-14 get pvc,pod                    # Bound, Running
```

`solution.sh` does the same and finds the default class by its annotation.

## Explanation

| Object or field | What it does | How to check |
| --- | --- | --- |
| PersistentVolumeClaim | A request for storage: size, access mode, class | `get pvc` |
| `storageClassName` | Which StorageClass (provisioner) makes the volume. Immutable once the PVC exists | `describe pvc` Events |
| StorageClass default annotation `storageclass.kubernetes.io/is-default-class` | Used when a PVC leaves `storageClassName` out | `get storageclass` shows `(default)` |
| `volumeBindingMode: WaitForFirstConsumer` | kind's class waits for a pod before provisioning. A PVC with no pod stays Pending, and that is normal | `get storageclass standard -o yaml` |
| `reclaimPolicy: Delete` | Deleting the PVC deletes the volume and its data | `get pv` |
| Pod `volumes` | Cannot be edited in place on a running or pending pod, so the pod is recreated too | `kubectl edit` refuses the change |

Tell the two Pendings apart by the events: "not found" means a real fault; "waiting for first consumer" means it is fine.

## Break it and redo

```bash
cka/troubleshooting/14-pvc-pending/reset.sh
cka/troubleshooting/14-pvc-pending/setup.sh
cka/troubleshooting/14-pvc-pending/verify.sh   # after your fix
```

Variant: ask for `ReadWriteMany` on the `standard` class and read why it fails, then drop `storageClassName` entirely and let the default class apply.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

On EKS the class maps to EBS through the EBS CSI driver. A missing driver add-on, or an IRSA role without the EBS permissions, gives the same Pending. A landing-zone guardrail that requires encrypted volumes shows up here too: a class without encryption may be denied by policy, and the PVC stays Pending with an access-denied event.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
