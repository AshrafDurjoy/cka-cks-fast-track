# Fake GPUs on a kind node (free M1 path for M20, M21, M23)

Lab: kind-cka on the M1 (free). Namespace `gpu-fake-01`.
Status: not run

## Scenario

Three trainer pods each ask for `nvidia.com/gpu: 1` and stay Pending, because no node has GPUs. Make `cka-worker2` advertise 4 GPUs so the scheduler places all 3 there. This is what the NVIDIA device plugin does on a real node, without the hardware.

## Solution

```bash
./setup.sh
kubectl label node cka-worker2 accelerator=gpu --overwrite
kubectl patch node cka-worker2 --subresource=status --type=json \
  -p '[{"op":"add","path":"/status/capacity/nvidia.com~1gpu","value":"4"}]'
./verify.sh
```

## Explanation

| Part | Job |
| --- | --- |
| Extended resource `nvidia.com/gpu` | A countable thing the scheduler tracks, like CPU but whole numbers only |
| Status subresource patch | Puts the count in node capacity; allocatable follows |
| `~1` in the path | JSON patch escape for `/` |
| Device plugin (real nodes) | Does the same patch through the kubelet, and also mounts the device into the container |

What fake GPUs teach: scheduling, taints, Kueue quotas (`gpu/kueue`), time-slicing counts (patch 16 instead of 4), cost recording rules with `gpu/fake/exporter.py`. What they cannot teach: real GPU memory, CUDA errors, vLLM throughput. Those need a paid session (`docs/m1-free-path.md`).

Fact source: Kubernetes docs task "Advertise Extended Resources for a Node" (not opened this cycle, not checked).

## Break it and redo

1. Scale trainer to 5: two stay Pending with `Insufficient nvidia.com/gpu`.
2. Ask for `nvidia.com/gpu: 0.5`: the API server rejects it, since extended resources are whole numbers.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same as testing an SCP or a service quota in a sandbox account before the real one: fake the expensive thing, prove the control logic for free, then spend once to confirm.

## Sources

- Kubernetes docs "Advertise Extended Resources for a Node" and "Device Plugins" (kubernetes.io): not opened this cycle, not checked.
