# 07. Release stuck on ImagePullBackOff

Lab: kind-cka
Status: not run

## Scenario

In `cka-ts-07`, the latest release of Deployment `shop` never finishes. One new pod is stuck, the old pods still serve. Get all 3 replicas Ready on a real, pinned nginx 1.27 tag.

```bash
cka/troubleshooting/07-image-pull/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-07 get pods                         # ErrImagePull, then ImagePullBackOff
kubectl -n cka-ts-07 describe pod <stuck-pod> | tail  # manifest for nginx:1.27.99-doesnotexist not found
kubectl -n cka-ts-07 rollout history deploy/shop
kubectl -n cka-ts-07 rollout undo deploy/shop         # back to nginx:1.27.3
kubectl -n cka-ts-07 rollout status deploy/shop
```

Equally valid: `kubectl -n cka-ts-07 set image deploy/shop nginx=nginx:1.27.3`.

## Explanation

| Field or command | What it does | How to check |
| --- | --- | --- |
| `image: repo:tag` | The kubelet asks the container runtime to pull it on the node | `describe pod` Events |
| `ErrImagePull` then `ImagePullBackOff` | First pull failed, then the kubelet waits longer between retries | `get pods` STATUS |
| Event text | Tells the cause apart: "not found" (bad tag or name), "unauthorized" or "pull access denied" (missing `imagePullSecrets`), "i/o timeout" (node has no route to the registry) | `describe pod` |
| `set image deploy/shop nginx=...` | `nginx` is the container name, not the image | `get deploy -o jsonpath='{..containers[*].name}'` |
| `rollout undo` | Switches back to the previous ReplicaSet's template | `rollout history` |
| `maxUnavailable` 25% (default) | Why only one new pod got stuck and the old ones kept serving | `get rs` |

Pin tags. `latest` changes under you and hides which version you are running. Digests (`@sha256:...`) pin even harder.

## Break it and redo

```bash
cka/troubleshooting/07-image-pull/reset.sh
cka/troubleshooting/07-image-pull/setup.sh
cka/troubleshooting/07-image-pull/verify.sh   # after your fix
```

Variant: point the image at a private registry name, read the "unauthorized" event, and create a `docker-registry` Secret plus `imagePullSecrets` (no real credentials; use a fake registry name).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

On EKS the same three causes map to cloud parts: a bad tag; the node role missing ECR pull permissions; or a private subnet with no route to ECR (no NAT gateway and no ECR VPC endpoints). The last one is a landing-zone design choice: private clusters need the `ecr.api`, `ecr.dkr` and S3 gateway endpoints (endpoint names not checked).

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
