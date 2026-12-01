# 15 Pin a model to the GPU node (labels, taints, tolerations)

Task: the `model` Deployment must run only on `cka-worker2`, which plays the GPU node. Other pods must stay off that node.

Find it:
```bash
kubectl -n s15 get pods                      # Pending
kubectl -n s15 describe pod -l app=model | tail   # didn't match node selector
kubectl get nodes --show-labels | grep accelerator
```
Fix (reference):
```bash
kubectl label node cka-worker2 accelerator=gpu
kubectl taint node cka-worker2 accelerator=gpu:NoSchedule
```
Explain, two halves:
- **Attract**: `nodeSelector: accelerator=gpu` lets the pod run only on nodes with that label. Labelling the node makes it a match.
- **Repel**: the taint keeps every pod off the node unless it has a matching toleration. The model pod has one, others do not.
- You need both. A label alone lets other pods land on the expensive node. A taint alone does not pull the model there.

On real GPU nodes the pod also asks for `nvidia.com/gpu: 1` in `resources.limits`. That needs the NVIDIA device plugin (phase 2).

Real-world tie: GPU cost control. A g5 node left running normal pods is money spent on nothing. Same idea as the GPU cost-tag guardrail in Project 2.
