# 11 Service has endpoints, but connections are refused

Symptom: `get endpoints` shows pod IPs, yet requests to the Service fail with "connection refused".

Find it:
```bash
kubectl -n s11 get endpoints web        # IPs listed, port 8080
kubectl -n s11 get svc web -o yaml | grep -A4 ports
kubectl -n s11 get pod -l app=web -o jsonpath='{.items[0].spec.containers[0].ports}'
```
Fix (reference):
```bash
kubectl -n s11 patch svc web --type=json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":80}]'
```
Explain: `port` is what clients call on the Service (80). `targetPort` is where traffic goes on the pod (must be 80 for nginx). The selector was right, so endpoints existed, but they pointed at a port nothing listens on. Compare with scenario 02, where the selector was wrong and there were no endpoints at all.

Real-world tie: same as a target group health check on the wrong port behind an ALB.
