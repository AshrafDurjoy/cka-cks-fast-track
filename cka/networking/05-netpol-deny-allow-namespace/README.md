# 05. NetworkPolicy default deny, then allow from a labelled namespace

Lab: kind-cka
Status: not run

## Scenario

Namespace `cka-net-05` runs Deployment `web` (`nginx:1.27.3`) behind Service `web` (port 80) and a pod `insider`. Two other namespaces each run a pod `client`: `cka-net-05-frontend` and `cka-net-05-other`. Today everyone can reach `web`.

Task:

1. In `cka-net-05`, deny all ingress traffic to every pod by default (policy name `default-deny-ingress`).
2. Allow ingress to pods `app=web` on TCP 80 only from namespaces labelled `team=frontend` (policy name `allow-frontend`).
3. Label namespace `cka-net-05-frontend` with `team=frontend`.

Result: frontend client reaches `web`, the other client and `insider` do not.

CNI assumption: kind's default CNI, kindnet, enforces NetworkPolicy from kind v0.24.0 onwards. On an older kind the API accepts policies but nothing enforces them, and `verify.sh` fails with "other namespace can still reach web". Fallback: recreate the cluster with Calico. In `labs/kind-config.yaml` add `networking: { disableDefaultCNI: true, podSubnet: 192.168.0.0/16 }`, create the cluster, then `kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.29.1/manifests/calico.yaml` and wait for `calico-node` pods to be Ready.

## Solution

```bash
# Status: not run
kubectl label ns cka-net-05-frontend team=frontend
kubectl apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: cka-net-05
spec:
  podSelector: {}
  policyTypes:
    - Ingress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend
  namespace: cka-net-05
spec:
  podSelector:
    matchLabels:
      app: web
  policyTypes:
    - Ingress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              team: frontend
      ports:
        - protocol: TCP
          port: 80
YAML
kubectl -n cka-net-05-frontend exec client -- curl -s -m 3 http://web.cka-net-05 | head -4
kubectl -n cka-net-05-other exec client -- curl -s -m 3 http://web.cka-net-05 || echo blocked
```

There is no `kubectl create networkpolicy`. Keep a minimal policy in your head or copy from the docs page "Network Policies" (allowed in the exam).

## Explanation

- `podSelector: {}`: empty selector selects every pod in the policy's namespace. Combined with `policyTypes: [Ingress]` and no `ingress` rules, it means "these pods accept no inbound traffic". This is the default-deny.
- `policyTypes`: which directions the policy governs. If you list `Ingress` only, egress stays open. If you omit the field, Kubernetes sets `Ingress`, plus `Egress` only if an `egress` section exists.
- Policies are additive allow lists. Once any policy selects a pod for a direction, only traffic that some policy allows gets through. There is no deny rule and no ordering, so `allow-frontend` simply adds an allowance on top of the deny.
- `spec.podSelector.matchLabels.app: web`: which pods the allow rule protects.
- `ingress[].from[].namespaceSelector`: source pods are any pod in namespaces whose labels match. Namespace labels, not names. That is why step 3 matters.
- Every namespace also has the automatic label `kubernetes.io/metadata.name=<name>`. Use it to allow a namespace by name without adding labels: `matchLabels: {kubernetes.io/metadata.name: cka-net-05-frontend}`.
- `ports[].port: 80`: the pod port (after Service DNAT), not the Service port. Here both are 80. If they differ, use the targetPort.
- Trap: a `from` entry with both `namespaceSelector` and `podSelector` in the same list item means AND (pods matching X in namespaces matching Y). As two separate list items (two dashes) it means OR. One dash changes the security boundary.
- Reply traffic is allowed automatically. Policies are stateful.

How to check:

```bash
# Status: not run
kubectl -n cka-net-05 get netpol
kubectl -n cka-net-05 describe netpol allow-frontend
kubectl get ns --show-labels | grep cka-net-05
```

What `verify.sh` tests: real connections. Frontend client gets the nginx page, the other client and `insider` time out, and a policy with an empty podSelector exists.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-05 delete netpol --all
kubectl label ns cka-net-05-frontend team-
./verify.sh    # FAIL
```

Start the stopwatch and redo all three steps. Second round: write the allow rule using `kubernetes.io/metadata.name` instead of a custom label.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

`default-deny-ingress` is a security group with no inbound rules, and the namespace label is the equivalent of a prefix list or a source security group reference: you allow "anything tagged as frontend", not a list of IPs. The pattern also maps to how you build guardrails: an SCP that denies broadly and a narrow allow for tagged principals (`aws:PrincipalTag/team = frontend`). The same risk exists too: whoever can label a namespace can grant themselves access, exactly as whoever can tag an IAM role can pass an ABAC condition. In a vended cluster, the namespace vending pipeline should own the `team` label and RBAC should stop tenants from patching namespace labels, just as you stop account owners from editing the tags your SCPs depend on.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
