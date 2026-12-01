# 01. Default deny NetworkPolicy plus allow rules

Lab: kind-cks
Status: not run

## Scenario

Namespace `cks-cs-01` runs two apps, `web` and `api` (both nginx on port 80), and two client pods, `frontend` (`role=frontend`) and `intruder` (`role=other`). Today every pod can talk to every pod and to anything outside the cluster.

Lock the namespace down:

1. Deny all ingress and all egress for every pod in the namespace by default.
2. Allow DNS egress (UDP and TCP 53) to CoreDNS in `kube-system`.
3. Allow `frontend` to reach `web` on TCP 80, and nothing else.
4. `intruder` must not reach `web`. `frontend` must not reach `api`.

```bash
# Status: not run
cks/cluster-setup/01-default-deny-netpol/setup.sh
cks/cluster-setup/01-default-deny-netpol/verify.sh     # FAIL before you start
```

## Solution

```bash
# Status: not run
kubectl --context kind-cks -n cks-cs-01 apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
spec:
  podSelector: {}
  policyTypes: ["Ingress", "Egress"]
YAML
```

Then the three allow policies in `solution.sh`: `allow-dns-egress`, `frontend-egress-to-web`, `web-ingress-from-frontend`.

```bash
# Status: not run
cks/cluster-setup/01-default-deny-netpol/solution.sh
cks/cluster-setup/01-default-deny-netpol/verify.sh     # PASS
```

## Explanation

How NetworkPolicy evaluates traffic:

- A pod with no policy selecting it is non-isolated: everything is allowed.
- Once any policy selects a pod for a direction (Ingress or Egress), that direction becomes deny by default for that pod. Only traffic matched by some rule in some policy is allowed.
- Policies are additive (a union of allows). There is no deny rule. You cannot write "allow all except X" with two policies; you write it with `ipBlock.except` (next scenario).
- A connection needs both sides to allow it: egress from the client pod and ingress to the server pod. That is why this lab needs both `frontend-egress-to-web` and `web-ingress-from-frontend`.

Fields in `default-deny-all`:

| Field | Meaning |
| --- | --- |
| `podSelector: {}` | Empty selector selects every pod in the namespace, including pods created later. |
| `policyTypes: ["Ingress", "Egress"]` | Both directions become isolated. If you omit `policyTypes`, Kubernetes sets Ingress, and Egress only if the policy has egress rules. So an explicit list is needed for an egress deny. |
| no `ingress` or `egress` keys | No allow rules, so nothing is allowed. `ingress: [{}]` would mean the opposite: allow all. |

Fields in the allow policies:

| Field | Meaning |
| --- | --- |
| `egress[].to[].namespaceSelector` + `podSelector` in the same list item | AND: pods labelled `k8s-app=kube-dns` in the namespace labelled `kubernetes.io/metadata.name=kube-system`. Two separate list items (two dashes) would be OR, which is a classic exam trap. |
| `kubernetes.io/metadata.name` | Label the apiserver sets on every namespace automatically (immutable), so you can select a namespace by name without labelling it yourself. |
| `ports[].protocol: UDP` and `TCP` port 53 | DNS uses UDP and falls back to TCP for large answers. Forget DNS and every egress policy looks broken because names never resolve. |
| `podSelector.matchLabels.app: web` | `kubectl create deployment web` labels pods `app=web`. Check with `kubectl get pods --show-labels`. |
| `ingress[].from[].podSelector` without a namespaceSelector | Pods in the policy's own namespace only. |

How to check:

```bash
# Status: not run
kubectl --context kind-cks -n cks-cs-01 get netpol
kubectl --context kind-cks -n cks-cs-01 describe netpol web-ingress-from-frontend
kubectl --context kind-cks -n cks-cs-01 exec frontend -- wget -qO- -T 3 http://web     # works
kubectl --context kind-cks -n cks-cs-01 exec intruder -- wget -qO- -T 3 http://web     # times out
kubectl --context kind-cks -n cks-cs-01 exec frontend -- wget -qO- -T 3 http://api     # times out
```

A timeout (not "connection refused") is the signature of a NetworkPolicy drop.

The CNI enforces policies, not the apiserver. If your CNI does not support NetworkPolicy, the objects are accepted and silently ignored. Test with a real connection, never just `kubectl get netpol`.

## Break it and redo

```bash
# Status: not run
cks/cluster-setup/01-default-deny-netpol/reset.sh
cks/cluster-setup/01-default-deny-netpol/setup.sh
```

Variations to practise:

- Write the policies from memory with the docs open only at the NetworkPolicy page. Start the stopwatch at setup, stop at PASS.
- Delete only `allow-dns-egress` and watch `frontend -> web` fail by name but work by ClusterIP (`kubectl get svc web`). That is the DNS trap.
- Split the DNS rule into two list items (namespaceSelector and podSelector each with its own dash) and explain why it now allows any pod in kube-system and any pod in your namespace.

Target: under 6 minutes.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A default deny NetworkPolicy is a security group with no inbound rules plus a NACL default deny, applied to every pod in the namespace automatically. The allow rules are security group references (`role=frontend` to `app=web` is like allowing `sg-frontend` into `sg-web` on 80) rather than CIDRs, so they survive scaling and IP churn.

In a landing zone you vend accounts with a baseline: VPC with no internet route until approved, flow logs on. Do the same with namespaces: the namespace vending pipeline (Terraform or a GitOps repo) creates the namespace, the default deny policy and the DNS allow in one change, so no team ever gets an open namespace. Treat a namespace without `default-deny-all` like an account without the baseline StackSet: a drift finding.

## Sources

- Kubernetes docs security pages, CIS Kubernetes Benchmark, `aquasecurity/kube-bench` README (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
