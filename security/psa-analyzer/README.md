# Pod Security Admission Analyzer
Levels: privileged, baseline, restricted
Modes: enforce, audit, warn
```bash
kubectl get ns <ns> --show-labels
kubectl label ns <ns> pod-security.kubernetes.io/enforce=restricted
```
