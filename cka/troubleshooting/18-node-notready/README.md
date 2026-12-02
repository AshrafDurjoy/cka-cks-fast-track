# Node NotReady Analyzer (B105)

Diagnoses why Kubernetes nodes are in NotReady state.

## Why Nodes Go NotReady

| Cause | Description |
|-------|-------------|
| Kubelet stopped | Kubelet process crashed or stopped |
| Memory pressure | Node running out of memory |
| Disk pressure | Node running out of disk space |
| PID pressure | Node running out of process IDs |
| CNI not ready | Network plugin not initialized |
| Network issues | Node cannot reach API server |

## Usage

```bash
# Analyze from YAML
python3 node_notready_analyzer.py node.yaml

# From kubectl
kubectl get node worker-1 -o yaml > node.yaml
python3 node_notready_analyzer.py node.yaml

# JSON output
python3 node_notready_analyzer.py --json node.yaml
```

## Example Output

```
Node: node-2
  Issue: resource_pressure
  Detail: MemoryPressure
  Problem Taints: 1
  Recommendations:
    - Check memory usage: free -h
    - Find memory-heavy processes: ps aux --sort=-%mem | head
    - Consider evicting pods or adding memory
    - Check kubelet eviction thresholds
```

## Diagnosis Path

```
Node Status -> Conditions -> Ready/Pressure -> Taints -> Kubelet Logs
```

## Node Conditions

| Condition | True means |
|-----------|-----------|
| Ready | Node is healthy, can run pods |
| MemoryPressure | Node is low on memory |
| DiskPressure | Node is low on disk |
| PIDPressure | Node is low on PIDs |
| NetworkUnavailable | Node network is misconfigured |

## Automatic Taints

When a node goes NotReady, Kubernetes automatically adds taints:

```
node.kubernetes.io/not-ready:NoSchedule
node.kubernetes.io/unreachable:NoSchedule
```

After 5 minutes (default), NoExecute taints are added and pods are evicted.

## Common Fixes

### Kubelet Stopped
```bash
# SSH to node
systemctl status kubelet
journalctl -u kubelet -n 100
systemctl restart kubelet
```

### Memory Pressure
```bash
free -h
ps aux --sort=-%mem | head -10
# Evict pods or add memory
```

### Disk Pressure
```bash
df -h
crictl rmi --prune          # Clean images
journalctl --vacuum-time=1d # Clean logs
du -sh /var/lib/kubelet/*
```

### CNI Not Ready
```bash
kubectl get pods -n kube-system | grep -E 'calico|flannel|weave|cilium'
kubectl logs -n kube-system <cni-pod>
ls /etc/cni/net.d/
```

## CKA Exam Relevance

This is essential CKA troubleshooting:
- Understanding node conditions
- Kubelet management
- Resource pressure handling
- Taint effects

## Tests

```bash
# Unit tests (21)
python3 tests/test_node_notready_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported YAML, does not connect to cluster.
