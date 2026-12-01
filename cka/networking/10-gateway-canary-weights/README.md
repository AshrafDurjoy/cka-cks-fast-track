# 10. Gateway API traffic split for a canary

Lab: kind-cka
Status: not run

## Scenario

`setup.sh` installs the Gateway API CRDs `v1.2.1` and NGINX Gateway Fabric `v1.6.1` (same as scenario 09), then creates in `cka-net-10`: Services `app-v1` (reply `v1`) and `app-v2` (reply `v2`), Gateway `canary-gw` (class `nginx`, HTTP 80, host `canary.acme.local`) and HTTPRoute `app` that sends 100% of traffic to `app-v1`.

Task: start a canary. Change HTTPRoute `app` so 80% of requests go to `app-v1` and 20% to `app-v2`. Do not create a second route.

## Solution

```bash
# Status: not run
kubectl -n cka-net-10 patch httproute app --type merge -p '
spec:
  rules:
    - backendRefs:
        - name: app-v1
          port: 80
          weight: 80
        - name: app-v2
          port: 80
          weight: 20
'
kubectl -n cka-net-10 exec client -- sh -c \
  'for i in $(seq 1 100); do curl -s -H "Host: canary.acme.local" http://nginx-gateway.nginx-gateway/; echo; done | sort | uniq -c'
```

Full route after the change:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: app
  namespace: cka-net-10
spec:
  parentRefs:
    - name: canary-gw
  hostnames:
    - canary.acme.local
  rules:
    - backendRefs:
        - name: app-v1
          port: 80
          weight: 80
        - name: app-v2
          port: 80
          weight: 20
```

## Explanation

- `rules[].backendRefs[].weight`: relative weight, integer 0 to 1,000,000. The share of a backend is its weight divided by the sum of weights in that rule. `80` and `20` equal `4` and `1`. Default weight is 1 when omitted, so two backends without weights split 50/50.
- `weight: 0`: keeps the backend listed but sends it nothing. Useful to stage v2 before shifting.
- The split is per request, chosen by the data plane, so with 100 requests you will not see exactly 20. `verify.sh` accepts 8 to 35 hits on `v2`.
- `kubectl patch --type merge` on `spec.rules` replaces the whole `rules` list (merge patch replaces lists, it does not merge them). That is fine here because there is one rule. With several rules use `kubectl edit` so you do not drop the others.
- A rule without `matches` matches every path (`PathPrefix /` is the default).
- Promotion path: 80/20, then 50/50, then 0/100, then remove `app-v1`. Rollback is one patch back to 100/0. Nothing restarts, only the data plane config changes.
- Ingress has no portable weight field. ingress-nginx does canary with annotations (`nginx.ingress.kubernetes.io/canary-weight`) on a second Ingress. Gateway API made it a core field, which is a reason the CKA added Gateway API.

How to check:

```bash
# Status: not run
kubectl -n cka-net-10 get httproute app -o jsonpath='{range .spec.rules[0].backendRefs[*]}{.name}={.weight}{"\n"}{end}'
kubectl -n cka-net-10 describe httproute app | grep -A5 Conditions
```

What `verify.sh` tests: weights are exactly 80 and 20 on `app-v1` and `app-v2` in one rule, the route is Accepted, and of 100 real requests through the gateway between 8 and 35 return `v2` and the rest return `v1`.

## Break it and redo

```bash
# Status: not run
./setup.sh     # resets the route to 100% app-v1
./verify.sh    # FAIL
```

Redo with `kubectl edit httproute app` instead of patch, against the stopwatch. Then practise the rollback (`weight: 100` and `weight: 0`) and time that too.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is an ALB forward action with weighted target groups, or Route 53 weighted records, which is how you do blue/green for shared platform services such as a new version of an internal artifact proxy. The same discipline applies: shift a small weight, watch error rate and latency in CloudWatch or Prometheus, then promote. In a pipeline the weight is a Terraform variable or a GitOps value, so promotion is a reviewed pull request and rollback is a revert, not a console click. Keep the old target alive at weight 0 until the change window closes, just as you keep the old Transit Gateway route table association until traffic has drained.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
