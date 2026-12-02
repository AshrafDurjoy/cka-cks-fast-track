# Service Endpoint Troubleshooter (B104)

Diagnoses why Kubernetes Services have no endpoints.

## Why Services Have No Endpoints

| Cause | Description |
|-------|-------------|
| Selector mismatch | Service selector doesn't match pod labels |
| No matching pods | No pods exist in namespace with matching labels |
| Pods not ready | Pods match but fail readiness probe |
| Port mismatch | targetPort doesn't match containerPort |

## Usage

```bash
# Analyze from YAML
python3 svc_endpoint_analyzer.py service.yaml pods.yaml

# From kubectl
kubectl get svc web-svc -o yaml > svc.yaml
kubectl get pods -l app=web -o yaml > pods.yaml
python3 svc_endpoint_analyzer.py svc.yaml pods.yaml

# JSON output
python3 svc_endpoint_analyzer.py --json svc.yaml
```

## Example Output

```
Service: default/web-svc
  Issue: selector_mismatch
  Detail: No pods match the selector
  Recommendations:
    - Check pod labels match selector: {'app': 'web'}
    - kubectl get pods -n <ns> --show-labels
    - Labels are case-sensitive (app: Web != app: web)
```

## Diagnosis Path

```
Service -> selector -> matching Pods -> readiness -> EndpointSlices
```

Follow this path in order:
1. **Selector**: Does any pod have all the labels?
2. **Namespace**: Are pods in the same namespace?
3. **Readiness**: Do matching pods pass readiness probe?
4. **Port**: Does targetPort match containerPort?

## Common Fixes

### Selector Mismatch
```bash
# Check pod labels
kubectl get pods --show-labels

# Check service selector
kubectl get svc <name> -o jsonpath='{.spec.selector}'

# Labels are CASE SENSITIVE!
# app: Web != app: web
```

### Not Ready Pods
```bash
# Check readiness
kubectl describe pod <name> | grep -A5 Readiness

# Check container logs
kubectl logs <pod>

# Check if probe endpoint responds
kubectl exec <pod> -- curl localhost:<probe-port>
```

### Port Mismatch
```bash
# Check service targetPort
kubectl get svc <name> -o yaml | grep targetPort

# Check container port
kubectl get pod <name> -o yaml | grep containerPort
```

## CKA Exam Relevance

This is a core CKA troubleshooting skill:
- Understanding Service selectors
- Label matching
- EndpointSlices
- Readiness probes

## Tests

```bash
# Unit tests (19)
python3 tests/test_svc_endpoint_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported YAML, does not connect to cluster.
