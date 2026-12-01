# 13. NetworkPolicy allow rule that allows nobody

Lab: kind-cka (needs a CNI that enforces NetworkPolicy, see `../README.md`)
Status: not run

## Scenario

In `cka-ts-13` there are two policies: a default deny on ingress and an allow rule for the client. The client is still blocked. Find out why and fix it. Pod `intruder` must stay blocked, and `default-deny-ingress` must stay. Writing egress and DNS policies from scratch is in `cka/networking/06-netpol-egress-dns-only`; this one is about debugging an existing policy set. (The folder name is historical.)

```bash
cka/troubleshooting/13-egress-dns/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-13 exec client -- wget -qO- -T 3 http://web     # times out
kubectl -n cka-ts-13 get networkpolicy
kubectl -n cka-ts-13 describe networkpolicy allow-client-to-web    # From: PodSelector: role=clinet
kubectl -n cka-ts-13 get pods --show-labels                        # client has role=client
kubectl -n cka-ts-13 patch networkpolicy allow-client-to-web --type=json \
  -p '[{"op":"replace","path":"/spec/ingress/0/from/0/podSelector/matchLabels","value":{"role":"client"}}]'
kubectl -n cka-ts-13 exec client -- wget -qO- -T 3 http://web     # Welcome to nginx
kubectl -n cka-ts-13 exec intruder -- wget -qO- -T 3 http://web   # still times out
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `podSelector: {}` with `policyTypes: [Ingress]` and no rules | Selects every pod in the namespace and allows no ingress | `describe networkpolicy default-deny-ingress` |
| `spec.podSelector` on the allow policy | Which pods the policy protects (`app=web`) | Must match the target pods |
| `ingress[].from[].podSelector` | Which pods may connect. Same namespace unless a `namespaceSelector` is added | Must match the client's labels exactly |
| `ports` | Which ports the allowed peers may use | `describe` shows them |

Policies add up. A pod is allowed if any policy that selects it allows the traffic. That is why the fix is to correct the allow rule, not to delete the deny. Labels are matched exactly, so a typo silently matches nothing, and Kubernetes gives no warning.

Debug order: list policies that select the target pod, read each `from` block, compare with `get pods --show-labels`.

## Break it and redo

```bash
cka/troubleshooting/13-egress-dns/reset.sh
cka/troubleshooting/13-egress-dns/setup.sh
cka/troubleshooting/13-egress-dns/verify.sh   # after your fix
```

Variant: move the client into another namespace and fix the policy with a `namespaceSelector` and a `podSelector` in the same `from` item (AND), then try them as two items (OR) and watch the intruder get in.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

The same trap as a security group rule that references the wrong source security group or a mistyped prefix list: the rule is there, it matches nothing. Default deny plus explicit allows is the same model as an SCP or firewall baseline. Fix the allow, never remove the baseline.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
