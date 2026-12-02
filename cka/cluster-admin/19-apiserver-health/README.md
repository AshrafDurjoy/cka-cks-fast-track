# API Server Health Checker

Diagnose Kubernetes API server health using livez/readyz/healthz endpoints.

## Quick Reference

**Health Endpoints:**
| Endpoint | Purpose | Action on Failure |
|----------|---------|-------------------|
| /livez | Is process alive? | Restart if fails |
| /readyz | Is server ready? | Route traffic away |
| /healthz | Legacy combined | Deprecated |

**Key Insight:**
- `/readyz` failing while `/livez` passes is NORMAL during startup
- Do NOT restart based on `/readyz` failures alone
- `/readyz` fails during: startup, etcd issues, watch cache init, shutdown

## Usage

```bash
# Check different endpoints
python3 apiserver_health.py --endpoint livez
python3 apiserver_health.py --endpoint readyz

# JSON output
python3 apiserver_health.py --json
```

## Troubleshooting Steps

```bash
# 1. Check health with verbose output
kubectl get --raw /livez?verbose
kubectl get --raw /readyz?verbose

# 2. Check specific components
kubectl get --raw /readyz/etcd
kubectl get --raw /readyz/informer-sync

# 3. Direct curl (from control plane)
curl -k https://localhost:6443/healthz

# 4. API server logs
journalctl -u kube-apiserver -n 100

# 5. For etcd issues
etcdctl endpoint health
systemctl status etcd
```

## Verbose Output Format

```
[+]ping ok
[+]log ok
[+]etcd ok
[-]informer-sync failed: not yet ready
```

`[+]` = passed, `[-]` = failed

## CKA Exam Tips
- Use `/livez` to check if process is alive
- Use `/readyz` to check if server can serve requests
- Do not confuse `/readyz` failure with dead process
- Always check verbose output to identify specific failures
