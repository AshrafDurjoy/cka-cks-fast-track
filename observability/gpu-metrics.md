# GPU metrics to know

Status: not checked. Names are the NVIDIA DCGM exporter defaults as remembered; confirm against the exporter's default counters file before relying on them.

| Metric | Meaning | Use |
| --- | --- | --- |
| `DCGM_FI_DEV_GPU_UTIL` | Percent of time a kernel was running | Idle-GPU alert, cost reports |
| `DCGM_FI_DEV_FB_USED`, `DCGM_FI_DEV_FB_FREE` | GPU memory used and free, MiB | Memory headroom for model weights and KV cache |
| `DCGM_FI_DEV_XID_ERRORS` | Last XID error code from the driver | Hardware fault alert, drain the node |
| `DCGM_FI_DEV_GPU_TEMP` | Temperature, C | Thermal throttling |
| `DCGM_FI_DEV_POWER_USAGE` | Power draw, W | Efficiency, cost per token |
| `DCGM_FI_PROF_GR_ENGINE_ACTIVE` | Profiling metric, closer to real busy time than GPU_UTIL | Better utilisation number where enabled |

Points interviewers probe:
- `GPU_UTIL` at 100% does not mean the GPU is used well; it means a kernel ran. Throughput per GPU (tokens per second) is the business number.
- On Kubernetes, `nvidia.com/gpu` requests are whole numbers unless time-slicing or MIG is set up. Requested-but-idle GPUs are the main waste.
- Join GPU metrics to pod labels (namespace, team) to charge back cost. The exporter adds pod labels when run with the pod-resources API (not checked).

Where these appear in this repo: `observability/rules/gpu-health.yaml`, `observability/runbooks/gpu-idle.md`, `tools/python/podhealth.py gpus`, backlog B14 and roadmap M23.
