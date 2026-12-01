# Sharing GPUs: time-slicing and MIG (Phase 1, roadmap M20)

Lab: EKS with a GPU node (paid, see `gpu/session-1` for the budget and teardown steps)
Status: not run


**Free M1 path:** see `docs/m1-free-path.md` (row for this lesson). Do the free path first, then spend only to confirm what it cannot show.

## Scenario

One GPU per small inference pod wastes most of the GPU. Make one physical GPU show up as 4 schedulable `nvidia.com/gpu` units with time-slicing, run 4 small pods on it, and explain when you would use MIG instead.

## Solution

```bash
kubectl -n nvidia-device-plugin apply -f gpu/scheduling/time-slicing-config.yaml
helm upgrade nvdp nvdp/nvidia-device-plugin -n nvidia-device-plugin --version <pinned> \
  --set config.name=time-slicing-config              # value name not checked
kubectl get node -l accelerator=gpu -o jsonpath='{.items[0].status.allocatable.nvidia\.com/gpu}'   # 4 instead of 1
# run 4 pods each asking nvidia.com/gpu: 1 and watch them share the card in nvidia-smi
```

## Explanation

| Approach | Isolation | Good for | Watch out |
| --- | --- | --- | --- |
| Whole GPU per pod (default) | Full | Training, large models | Waste for small models |
| Time-slicing | None for memory; turns on compute | Dev, notebooks, small bursty inference | One pod can use all memory and crash the others |
| MIG | Hardware slices with their own memory and compute | Multi-tenant inference on large GPUs that support it | Fixed slice sizes; reconfiguring drains the node |
| MPS | Shared contexts, concurrent kernels | Many small processes from one owner | Weak fault isolation |

MIG notes (not checked): the device plugin advertises slices either as `nvidia.com/gpu` (`single` strategy) or as named resources such as `nvidia.com/mig-1g.10gb` (`mixed` strategy); the GPU Operator's MIG manager applies a slice layout from a node label.

## Break it and redo

1. Run 5 pods with `nvidia.com/gpu: 1` on a time-sliced node with 4 replicas: the fifth stays Pending.
2. Give one pod a large model and watch the others fail with out-of-memory errors. That is the isolation gap.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same trade-off as shared versus dedicated tenancy: shared is cheaper, dedicated is isolated. A platform team picks per workload class and writes the rule down, then enforces it with node pools and quotas.

## Sources

- `NVIDIA/k8s-device-plugin` README (time-slicing and MIG strategies), `NVIDIA/gpu-operator` docs: not opened this cycle, not checked.
