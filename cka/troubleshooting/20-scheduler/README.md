# Scheduler Troubleshooter

Diagnose FailedScheduling events and Pending pods.

## Quick Reference

**Common FailedScheduling Reasons:**
| Reason | Category | Fix |
|--------|----------|-----|
| Insufficient cpu/memory | Resources | Reduce requests or add nodes |
| Node(s) had taints | Taints | Add toleration or remove taint |
| Node affinity/selector | Affinity | Relax rules or label nodes |
| Volume binding | Storage | Check PV node affinity |
| Node unschedulable | Cordoned | kubectl uncordon |

**Key Insight:**
- "0/N nodes available" means ALL constraints failed on all nodes
- First reason listed is NOT necessarily the only problem
- Check all reasons before scaling nodes

## Usage

```bash
# Analyze FailedScheduling message
python3 scheduler_troubleshooter.py --message "0/3 nodes are available: 3 Insufficient cpu"

# JSON output
python3 scheduler_troubleshooter.py --json
```

## Troubleshooting Steps

```bash
# 1. Check pod events
kubectl describe pod <pod> | grep -A10 Events

# 2. Check node resources
kubectl describe nodes | grep -A5 "Allocated resources"

# 3. Check node taints
kubectl describe nodes | grep Taints

# 4. Check node labels
kubectl get nodes --show-labels

# 5. Check PVC status
kubectl get pvc

# 6. Check scheduling events
kubectl get events --field-selector reason=FailedScheduling
```

## CKA Exam Tips
- Always read the FULL FailedScheduling message
- Multiple reasons can apply simultaneously
- Check if nodes are cordoned first
- Taints require tolerations on pods
- nodeSelector is simpler than nodeAffinity
