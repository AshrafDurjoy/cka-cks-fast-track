# 06 NetworkPolicy blocks traffic

Symptom: the Service exists, pods are Ready, but requests time out.

Find it:
```bash
kubectl -n s06 get networkpolicy
kubectl -n s06 describe networkpolicy default-deny-ingress
```
Fix (reference): apply a policy that allows ingress to `app=web` on port 80 from pods in the namespace. See `fix.sh`.

Explain: a policy with an empty `podSelector` selects every pod. With policyTypes Ingress and no rules, all ingress is denied. A second policy adds an allow. Policies add together.
Only works if the network plugin enforces policies.
