# Runbook: GPU alerts (GPUIdle, GPUMemoryNearlyFull, GPUXidErrors)

Status: not run. Only relevant where the DCGM exporter runs (GPU session 1 onwards).

**GPUIdle:** a GPU under 10% busy for an hour. Cost, not an outage.
1. `kubectl get pods -A -o wide --field-selector spec.nodeName=<node>`: who holds the GPU?
2. `python3 -m tools.python.podhealth gpus --nodes nodes.json --pods pods.json`: requested versus allocatable.
3. Fix: scale the idle workload down, or let the cluster autoscaler remove the node. Record the hours saved.

**GPUMemoryNearlyFull:** the next model load or long request may fail.
1. Check model size, context length and batch size against GPU memory (capacity maths in `tools/python/bench.py`).
2. Fix: lower max batch or context, use a smaller quantisation, or move to a bigger GPU.

**GPUXidErrors:** the driver reported a hardware or driver fault.
1. `kubectl cordon <node>` and `kubectl drain <node> --ignore-daemonsets --delete-emptydir-data`.
2. Collect the XID code from the exporter labels or node logs; replace the node.
3. Escalate to the cloud provider if it repeats on new hardware.
