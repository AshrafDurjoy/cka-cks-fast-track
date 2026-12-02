# Policy as code with Kyverno (backlog B39)

Lab: kind-cka on the M1. Free. Namespace `sec-pol-01`.
Status: not run. YAML parses here; the Kyverno CLI, the controller and cosign were not run. Policy and test schemas are from memory, not checked.

## Scenario

Security is required in 8 of 24 ads (`docs/research/ads.md`). Turn four platform rules into admission policies with tests first: pinned images only, owner and cost labels on every pod, Pod Security "restricted", and only images signed by your CI.

## Solution

```bash
kyverno test security/policy/                          # offline: 6 expected results
helm repo add kyverno https://kyverno.github.io/kyverno/
helm install kyverno kyverno/kyverno -n kyverno --create-namespace --version <pinned>   # version not checked
kubectl create ns sec-pol-01
kubectl apply -f security/policy/disallow-latest-tag.yaml -f security/policy/require-labels.yaml -f security/policy/restricted-pss.yaml
kubectl apply -f security/policy/resources.yaml        # only good-pod is admitted; read each denial message
kubectl get policyreport -A                            # background scan results for existing pods
```

Signed images (needs a registry you push to):

```bash
cosign generate-key-pair                               # put cosign.pub into verify-images.yaml
cosign sign --key cosign.key ghcr.io/ashrafdurjoy/demo-web@sha256:<digest>
kubectl apply -f security/policy/verify-images.yaml
kubectl -n sec-pol-01 run signed --image=ghcr.io/ashrafdurjoy/demo-web:<tag>     # admitted, digest pinned
kubectl -n sec-pol-01 run unsigned --image=ghcr.io/ashrafdurjoy/other:<tag>      # denied
```

## Explanation

| Policy | Blocks | Why it matters |
| --- | --- | --- |
| `disallow-latest-tag` | `:latest` and untagged images | Rollbacks and audits need to know exactly what ran |
| `require-labels` | Pods without `team` and `cost-centre` | Ownership for incidents, chargeback (design 19) |
| `restricted-pss` | Privileged, root, extra capabilities | Same rules as Pod Security Admission, but with scoped exceptions and reports |
| `verify-images` | Images not signed by the CI key | Supply chain: only what CI built and scanned can run |

| | Kyverno | OPA Gatekeeper |
| --- | --- | --- |
| Policy language | YAML with patterns and JMESPath | Rego |
| Mutation and image verification | Built in | Mutation yes; image signatures need extra tools |
| Testing | `kyverno test` with resources and expected results | `gator verify` or Rego unit tests |
| Good fit | Platform teams writing Kubernetes-shaped rules | Teams already using OPA elsewhere (Terraform, APIs) |

Rollout pattern: `validationFailureAction: Audit` first, read policy reports for a week, fix offenders, then `Enforce`.

## Break it and redo

1. Switch `require-labels` to `Audit` and find the offenders in `kubectl get policyreport -A`.
2. Add a mutate rule that fills `cost-centre` from a namespace label, and a test case for it.
3. Write the latest-tag rule in Rego for Gatekeeper and compare length and readability.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Admission policies are SCPs for the cluster: guardrails that deny at the API, rolled out in audit mode first, with tests that prove each deny. Tag policies and required labels solve the same ownership problem.

## Sources

- Kyverno docs (validate, foreach, podSecurity, verifyImages, CLI test), Sigstore cosign docs, OPA Gatekeeper docs: not opened this cycle, not checked.
