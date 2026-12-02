# Pod Pending State Analyzer (B103)

Diagnoses why pods are stuck in Pending state and provides fix recommendations.

## Why Pods Stay Pending

Unlike CrashLoopBackOff (pod starts then fails), Pending means the scheduler
cannot find a suitable node to run the pod at all.

| Cause | Description |
|-------|-------------|
| Insufficient resources | No node has enough CPU/memory/GPU |
| Node selector mismatch | No nodes have required labels |
| Taint not tolerated | Nodes have taints pod doesn't tolerate |
| PVC not bound | Storage not available |
| Affinity conflict | Affinity rules can't be satisfied |
| Topology constraint | Spread constraints can't be met |

## Usage

```bash
# Analyze from YAML
python3 pending_analyzer.py pod.yaml events.yaml

# From kubectl (collect pod and events)
kubectl get pod stuck-pod -o yaml > pod.yaml
kubectl get events --field-selector involvedObject.name=stuck-pod -o yaml > events.yaml
python3 pending_analyzer.py pod.yaml events.yaml

# JSON output
python3 pending_analyzer.py --json pod.yaml
```

## Example Output

```
Pod: default/stuck-cpu
  Reason: insufficient_resources
  Detail: cpu
  Recommendations:
    - Reduce cpu requests if over-provisioned
    - Scale up cluster or add nodes with more capacity
    - Check if other pods can be evicted or rescheduled
```

## Common Fixes

### 1. Insufficient Resources
```bash
# Check node capacity
kubectl describe nodes | grep -A5 "Allocatable"

# Check what's using resources
kubectl top pods -A

# Reduce pod requests if over-provisioned
# Or add more nodes
```

### 2. Node Selector Mismatch
```bash
# Check node labels
kubectl get nodes --show-labels

# Add label to node
kubectl label node <name> <key>=<value>
```

### 3. Taint Not Tolerated
```bash
# Check node taints
kubectl describe nodes | grep Taints

# Add toleration to pod
tolerations:
- key: "dedicated"
  operator: "Equal"
  value: "gpu"
  effect: "NoSchedule"

# Or remove taint from node
kubectl taint nodes <name> <key>-
```

### 4. PVC Not Bound
```bash
# Check PVC status
kubectl get pvc

# Check StorageClass
kubectl get sc

# Check PV availability
kubectl get pv
```

## CKA Exam Relevance

Troubleshooting pending pods is a core CKA skill:
- Understanding scheduler decisions
- Resource requests and limits
- Node selectors and taints
- PVC and storage issues

## Tests

```bash
# Unit tests (21)
python3 tests/test_pending_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported YAML, does not connect to cluster.
