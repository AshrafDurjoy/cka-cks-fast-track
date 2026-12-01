# 15. Pin a model to the GPU node: labels, taints, tolerations

Lab: kind-cka (no real GPU; `cka-worker2` plays the GPU node)
Status: not run

## Scenario

In `cka-ts-15`, Deployment `model` is Pending. Make it run on `cka-worker2`, and make sure ordinary pods without the toleration can no longer be scheduled there. This changes node labels and taints, so run `reset.sh` after.

```bash
cka/troubleshooting/15-gpu-node-pinning/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-15 get pods                                   # Pending
kubectl -n cka-ts-15 describe pod -l app=model | tail -5        # didn't match Pod's node affinity/selector
kubectl get nodes -L accelerator                                # nobody has the label
kubectl label node cka-worker2 accelerator=gpu
kubectl taint node cka-worker2 accelerator=gpu:NoSchedule
kubectl -n cka-ts-15 get pods -o wide                           # Running on cka-worker2
```

## Explanation

| Piece | Job | How to check |
| --- | --- | --- |
| Node label `accelerator=gpu` | Makes the node match | `get nodes -L accelerator` |
| Pod `nodeSelector` | Pod may only go to nodes with every listed label (attract) | `get pod -o yaml` |
| Node taint `accelerator=gpu:NoSchedule` | Keeps every pod off the node unless it tolerates the taint (repel) | `describe node cka-worker2 | grep Taints` |
| Pod `tolerations` | Lets this pod ignore that taint. A toleration alone does not pull the pod to the node | `get pod -o yaml` |
| `NoSchedule` vs `NoExecute` | NoSchedule stops new pods; NoExecute also evicts running ones | Try both |

You need both halves. A label alone lets other pods land on the expensive node. A taint alone keeps others off but does not pull the model there. `nodeAffinity` is the richer version of `nodeSelector` (In, NotIn, preferred rules).

On a real GPU node the pod also sets `resources.limits: {nvidia.com/gpu: 1}`. That extended resource is advertised by the NVIDIA device plugin; GPUs are whole numbers unless time-slicing or MIG is configured (roadmap M20, not checked).

## Break it and redo

```bash
cka/troubleshooting/15-gpu-node-pinning/reset.sh
cka/troubleshooting/15-gpu-node-pinning/setup.sh
cka/troubleshooting/15-gpu-node-pinning/verify.sh   # after your fix
```

Variant: replace `nodeSelector` with `requiredDuringSchedulingIgnoredDuringExecution` node affinity, then add a `preferred` rule and watch it fall back when the node is cordoned.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

GPU cost control. A GPU node running ordinary pods is money spent on nothing. In EKS the node group carries the label and taint from Terraform, and a guardrail (the GPU cost-tag rule in `terraform/modules/ai-guardrails`) makes sure the instances are tagged to a cost centre. Same idea as dedicated tenancy: attract the right workload, repel everything else.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
