# Paid run sheet: 2-node GPU training (M29)

Status: not run. This costs money. Do the free CPU run (README) first, then this once, to see what CPU cannot show: NCCL over a real network and GPU all-reduce speed. Budget rules: `docs/gpu-spend.md`.

## Before (no cost yet)

- [ ] Budget alarm exists and was tested (`terraform/eks-lab/budget.tf`)
- [ ] GPU quota for the instance family approved in the region
- [ ] Free CPU run passed: resume works, checkpoints in LocalStack
- [ ] A teardown command written down and ready
- [ ] Timer set: stop at 2 hours whatever happens

## Run

| Step | Command (not checked) | Record |
| --- | --- | --- |
| 1 | Scale the GPU node group to 2 nodes (`terraform/eks-lab`, `gpu_desired = 2`) | Start time |
| 2 | Device plugin up, `kubectl get nodes -o jsonpath='{..allocatable.nvidia\.com/gpu}'` | GPUs per node |
| 3 | Run `nccl-tests` `all_reduce_perf` across both nodes as a 2-pod job | Bus bandwidth (GB/s) |
| 4 | Change `job.yaml`: backend `nccl`, `nvidia.com/gpu: 1` per pod, a CUDA PyTorch image | Step time |
| 5 | Kill one pod mid-run, watch resume from the last checkpoint | Lost steps, resume time |
| 6 | `NCCL_DEBUG=INFO` logs: which transport was used | Socket or EFA |
| 7 | Scale the node group to 0, check the console shows no GPU instances | End time, cost |

## After

| Date | Nodes and type | Minutes | Cost | Bus bandwidth | Step time GPU vs CPU | Lesson |
| --- | --- | --- | --- | --- | --- | --- |

Teardown is not optional: the node group back to 0, then confirm in the billing console the next day.
