# 02 Service has no endpoints

Symptom: pods are Running, but the Service gives no answer.

Find it:
```bash
kubectl -n s02 get endpoints web          # empty
kubectl -n s02 get svc web -o yaml | grep -A2 selector
kubectl -n s02 get pods --show-labels
```
Fix (reference):
```bash
kubectl -n s02 patch svc web -p '{"spec":{"selector":{"app":"web"}}}'
```
Explain: a Service finds pods by label selector. The selector said `wbe`, the pods say `web`. No match, so no endpoints.
