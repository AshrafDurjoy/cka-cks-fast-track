# CrashLoopBackOff Troubleshooter

Diagnose container crash issues and exit codes.

## Quick Reference

**Exit Code Cheat Sheet:**
| Code | Category | Meaning |
|------|----------|---------|
| 0 | Success | Normal exit |
| 1 | Error | Application error |
| 137 | OOMKilled | Killed by SIGKILL (128+9) |
| 139 | Crash | Segmentation fault (128+11) |
| 143 | Terminated | SIGTERM received (128+15) |

**Common CrashLoopBackOff Causes:**
1. OOMKilled: Container exceeded memory limit
2. Application error: Bad config, missing dependency
3. Liveness probe failure: Health check timing
4. Missing resources: ConfigMap, Secret not found

## Usage

```bash
# Interpret exit code
python3 crashloop_analyzer.py --exit-code 137

# JSON output
python3 crashloop_analyzer.py --json

# Run tests
python3 tests/test_crashloop_analyzer.py -v
```

## Troubleshooting Steps

```bash
# 1. See what's happening
kubectl describe pod <name>
kubectl get events -n <ns> --field-selector involvedObject.name=<pod>

# 2. Check logs (current and previous)
kubectl logs <pod>
kubectl logs <pod> --previous

# 3. For OOMKilled
kubectl top pod <name>  # Current usage
kubectl describe pod | grep -A5 "Limits"  # Configured limits

# 4. For probe failures
kubectl describe pod | grep -A10 "Liveness"
```

## CKA Exam Tips
- CrashLoopBackOff is a symptom, not a cause
- Always check logs first (--previous for last run)
- Exit code 137 = OOMKilled (memory limit)
- Backoff increases: 10s, 20s, 40s... up to 5 minutes
