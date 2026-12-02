# Node Conditions Analyzer

Analyze Kubernetes node conditions.

## Conditions Reference

| Condition | True | False |
|-----------|------|-------|
| Ready | Healthy | Critical |
| MemoryPressure | Warning | Healthy |
| DiskPressure | Warning | Healthy |
| PIDPressure | Warning | Healthy |
| NetworkUnavailable | Critical | Healthy |

## Usage

```bash
python3 node_conditions.py --json
kubectl describe node <node> | grep -A10 Conditions
```
