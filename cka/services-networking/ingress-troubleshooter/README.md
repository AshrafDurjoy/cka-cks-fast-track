# Ingress Troubleshooter (B106)

Diagnoses Kubernetes Ingress issues and common HTTP errors.

## Common Ingress Errors

| Error | Cause | Fix |
|-------|-------|-----|
| 404 | Path not matched | Check path, pathType, host header |
| 503 | No healthy backend | Check Service endpoints, pod readiness |
| 502 | Bad gateway | Check pod logs, container crashed |
| 504 | Timeout | Backend slow, increase timeouts |

## Usage

```bash
# Analyze from YAML
python3 ingress_analyzer.py ingress.yaml service.yaml

# Diagnose error code
python3 ingress_analyzer.py --error 503

# From kubectl
kubectl get ingress,svc,secret -o yaml > resources.yaml
python3 ingress_analyzer.py resources.yaml

# JSON output
python3 ingress_analyzer.py --json ingress.yaml
```

## Example Output

```
Ingress: default/broken-ingress
  Issues:
    - Service api-svc not found in namespace default
  Recommendations:
    - kubectl get svc -n <namespace>
    - Check service name spelling and namespace
```

## Diagnosis Checklist

### 404 Not Found
```bash
# Check ingress rules
kubectl describe ingress <name>

# Verify host header matches
curl -H "Host: example.com" http://<ingress-ip>/

# Check pathType
# Prefix: /api matches /api, /api/, /api/v1
# Exact: /api matches only /api
```

### 503 Service Unavailable
```bash
# Check service has endpoints
kubectl get endpoints <service>

# Check pods are ready
kubectl get pods -l <selector>

# Check port mapping
kubectl get svc <name> -o yaml | grep port
```

### 502 Bad Gateway
```bash
# Check pod logs
kubectl logs <pod>

# Check if pod is crashing
kubectl get pods -w

# Check resource limits
kubectl describe pod <name> | grep -A5 Limits
```

## Common Issues

### Missing Service
```yaml
# Wrong
backend:
  service:
    name: web-svc  # Typo? web-service?

# Fix: Check exact service name
kubectl get svc
```

### Port Mismatch
```yaml
# Ingress points to port 8080
backend:
  service:
    name: web-svc
    port:
      number: 8080  # Must match Service port!

# Service exposes port 80
ports:
  - port: 80  # Mismatch!
```

### IngressClass Missing
```yaml
# If using ingressClassName
spec:
  ingressClassName: nginx  # Must exist!

# Check available classes
kubectl get ingressclass
```

### TLS Secret Missing
```yaml
tls:
  - hosts:
    - example.com
    secretName: tls-secret  # Must exist!

# Create TLS secret
kubectl create secret tls tls-secret \
  --cert=cert.pem --key=key.pem
```

## CKA Exam Relevance

Ingress is core CKA material:
- Creating Ingress resources
- Understanding path matching
- TLS termination
- IngressClass selection

## Tests

```bash
# Unit tests (17)
python3 tests/test_ingress_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported YAML, does not connect to cluster.
