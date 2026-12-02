# ConfigMap/Secret Troubleshooter

Diagnose ConfigMap and Secret mounting issues.

## Mount Types
- **volume**: Mounted as files in a directory
- **envFrom**: All keys as environment variables
- **env.valueFrom**: Single key as env variable

## Common Issues
- Not found: Wrong name or namespace
- Key not found: Wrong key name (case-sensitive)
- Permission denied: RBAC issue

## Commands
```bash
kubectl get configmap,secret -n <namespace>
kubectl describe pod <pod> | grep -A10 Events
```
