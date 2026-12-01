# 02. Block pod egress to node metadata (169.254.169.254)

Lab: kind-cks
Status: not run

## Scenario

Pods in `cks-cs-02` can reach the cloud instance metadata service at `169.254.169.254`. On a cloud node that endpoint hands out the node's IAM credentials to anyone who asks from the node network, and pod traffic leaves through the node. A compromised pod would get the node role.

Create a NetworkPolicy in `cks-cs-02` that:

1. Applies to every pod in the namespace.
2. Allows all other egress (internet and in-cluster, including DNS).
3. Blocks egress to `169.254.169.254/32`.

The `workload` pod must still reach the `catalog` service.

```bash
# Status: not run
cks/cluster-setup/02-block-node-metadata/setup.sh
cks/cluster-setup/02-block-node-metadata/verify.sh     # FAIL
```

## Solution

```bash
# Status: not run
kubectl --context kind-cks -n cks-cs-02 apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-node-metadata
spec:
  podSelector: {}
  policyTypes: ["Egress"]
  egress:
    - to:
        - ipBlock:
            cidr: 0.0.0.0/0
            except:
              - 169.254.169.254/32
    - to:
        - namespaceSelector: {}
YAML
cks/cluster-setup/02-block-node-metadata/verify.sh     # PASS
```

## Explanation

| Field | Meaning |
| --- | --- |
| `podSelector: {}` | Every pod in the namespace. |
| `policyTypes: ["Egress"]` | Egress becomes isolated; only listed destinations are allowed. Ingress is untouched. |
| `ipBlock.cidr: 0.0.0.0/0` | Allow any IPv4 destination. |
| `ipBlock.except: [169.254.169.254/32]` | Carve one address out of the allow. `except` entries must sit inside `cidr`. This is the only way to "deny one thing" in NetworkPolicy, since policies only add allows. |
| second rule `namespaceSelector: {}` | Allow egress to every pod in every namespace. The spec says `ipBlock` is meant for traffic outside the cluster, and whether it matches pod IPs is up to the CNI. Adding a selector rule makes in-cluster traffic (DNS to CoreDNS, `catalog`) work on every CNI. |

Why two `- to:` items: each item in `egress` is a separate rule, and rules are ORed. Traffic is allowed if any rule matches.

What it does not cover:

- `hostNetwork: true` pods use the node network namespace. NetworkPolicy does not apply to them, so they still reach the metadata IP. Block hostNetwork with Pod Security `baseline` or stricter.
- IPv6 metadata (`fd00:ec2::254` on AWS Nitro). If the cluster is dual stack, add `::/0` with that address in `except`.
- Another policy that allows `0.0.0.0/0` without the `except` re-opens it, because policies are additive. `verify.sh` checks for that.

How to check:

```bash
# Status: not run
kubectl --context kind-cks -n cks-cs-02 describe netpol deny-node-metadata
kubectl --context kind-cks -n cks-cs-02 exec workload -- wget -qO- -T 3 http://catalog
kubectl --context kind-cks -n cks-cs-02 exec workload -- wget -qO- -T 3 http://169.254.169.254/latest/meta-data/   # times out
```

On kind nothing listens on 169.254.169.254, so the last command fails with or without the policy. `verify.sh` therefore checks the policy content plus the allowed path. On a real EC2 based node (EKS with IMDS reachable), the same `wget` returns the metadata index before the policy and times out after it. Test it there before you trust it.

## Break it and redo

```bash
# Status: not run
cks/cluster-setup/02-block-node-metadata/reset.sh
cks/cluster-setup/02-block-node-metadata/setup.sh
```

Break variations:

- Apply only the `ipBlock` rule (no `namespaceSelector` rule). On some CNIs `catalog` still works, on others it breaks. Know why.
- Add a second policy `allow-all-egress` with `egress: [{}]`. Run `verify.sh` and see it fail: additive policies undo the carve out.
- Put `169.254.169.254/32` in `cidr` and `0.0.0.0/0` in `except`: the apiserver rejects it (except must be inside cidr). Read the error.

Target: under 3 minutes from a blank editor.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the pod level version of the IMDS controls you already enforce at account level: require IMDSv2 (`HttpTokens=required`) and set the hop limit to 1 (`HttpPutResponseHopLimit=1`) in launch templates, with an SCP that denies `ec2:RunInstances` when `ec2:MetadataHttpTokens` is not `required`. With hop limit 1 the IMDSv2 token response cannot cross the extra hop into a pod's network namespace, so pods cannot get a token. The NetworkPolicy adds a second layer that also covers IMDSv1 and nodes you do not control.

On EKS the end state is: pods get AWS credentials only through IRSA or EKS Pod Identity (see `system-hardening/08`), never from the node role, and the node role keeps only what the kubelet and CNI need. Put this policy in the namespace vending baseline next to `default-deny-all`, the same way the account baseline ships the IMDS launch template defaults.

## Sources

- Kubernetes docs security pages, CIS Kubernetes Benchmark, `aquasecurity/kube-bench` README (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
