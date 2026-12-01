# 13 Default-deny egress breaks DNS

Symptom: after a "deny all egress" policy, pods cannot reach anything, even services in their own namespace. The error is "bad address", not a timeout.

Find it:
```bash
kubectl -n s13 get networkpolicy
kubectl -n s13 run t --rm -it --image=busybox:1.36 --restart=Never -- nslookup web   # fails
```
Fix (reference): add an egress policy that allows DNS to CoreDNS and HTTP to `app=web`. See `fix.sh`.

Explain, field by field:
- `policyTypes: ["Egress"]` with no rules denies all outbound traffic from selected pods.
- DNS lookup is outbound traffic too: UDP and TCP 53 to the CoreDNS pods in `kube-system`.
- `namespaceSelector` and `podSelector` in the SAME list item means "pods with this label in that namespace" (AND). As two separate items they would mean OR. This is a classic exam trap.
- `kubernetes.io/metadata.name` is a label every namespace gets automatically.

Needs a network plugin that enforces NetworkPolicy (see the note in `../README.md`).

Real-world tie: like a default-deny security group with an explicit rule to the Route 53 Resolver endpoint.
