# NetworkPolicy Analyzer (B101)

Analyzes Kubernetes NetworkPolicies for isolation, default deny, and common issues.

## What It Checks

### Policy Analysis
| Check | Description |
|-------|-------------|
| Default deny ingress | Namespace has policy that blocks all ingress |
| Default deny egress | Namespace has policy that blocks all egress |
| DNS egress | Egress policy allows UDP/53 to kube-system |
| Overly permissive | Rules with no selectors or ports |

### Pod Isolation
| Check | Description |
|-------|-------------|
| Ingress isolated | At least one ingress policy selects the pod |
| Egress isolated | At least one egress policy selects the pod |

## Usage

```bash
# Analyze YAML files
python3 netpol_analyzer.py policies/*.yaml

# Analyze from kubectl
kubectl get networkpolicy -A -o yaml > policies.yaml
python3 netpol_analyzer.py policies.yaml

# JSON output for scripting
python3 netpol_analyzer.py --json policies.yaml
```

## Example Output

```
Total policies: 3
Namespaces with default deny ingress: 1
Namespaces with default deny egress: 0

Namespace: default
  Policies: default-deny-ingress, allow-web
  Default deny ingress: True
  Default deny egress: False

Issues:
  [WARNING] prod/egress-no-dns
    Egress policy without DNS allow rule
    -> Add rule allowing UDP/53 to kube-system for DNS resolution
```

## Common Issues

### 1. Egress Without DNS
When you apply an egress policy, pods can no longer resolve DNS unless you
explicitly allow UDP/53 to CoreDNS in kube-system.

**Fix:**
```yaml
egress:
- to:
  - namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: kube-system
  ports:
  - port: 53
    protocol: UDP
```

### 2. No Default Deny
Without a default deny policy, all pods accept traffic by default. Apply:
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes:
  - Ingress
```

### 3. Policy Not Enforced
NetworkPolicies require a CNI that enforces them (Calico, Cilium, etc.).
The API accepts policies even if nothing enforces them.

## CKA/CKS Exam Relevance

- CKA: Basic NetworkPolicy configuration
- CKS: Default deny, namespace isolation, pod-to-pod restrictions

## Tests

```bash
# Unit tests (24)
python3 tests/test_netpol_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Does not verify CNI enforcement.
