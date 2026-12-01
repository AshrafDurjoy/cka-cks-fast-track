# 01. Pin an image by digest

Lab: kind-cks
Status: not run

## Scenario

Deployment `api` in `cks-sc-01` uses `nginx:1.27.3`. A tag is a moving pointer: anyone who can push to the repository can change what it means. Pin `api` to the exact image it runs now, by its sha256 digest.

```bash
cks/supply-chain/01-pin-image-digest/setup.sh
```

## Solution

```bash
kubectl --context kind-cks -n cks-sc-01 get pod -l app=api -o jsonpath='{.items[0].status.containerStatuses[0].imageID}'
# docker.io/library/nginx@sha256:<64 hex>
kubectl --context kind-cks -n cks-sc-01 set image deploy/api nginx=nginx@sha256:<64 hex>
kubectl --context kind-cks -n cks-sc-01 rollout status deploy/api
```

Other ways to get a digest before deploying: `crane digest nginx:1.27.3`, `docker buildx imagetools inspect nginx:1.27.3`, or `skopeo inspect` (tools not installed by this repo; not checked).

## Explanation

| Item | What it is | How to check |
| --- | --- | --- |
| Tag (`nginx:1.27.3`) | A name that points at a manifest; can be moved | Re-push and the tag changes |
| Digest (`nginx@sha256:...`) | Hash of the manifest; changes if one byte changes | `imageID` in pod status |
| Multi-arch images | The tag points at an index; the node pulls the platform manifest. Pin the index digest for portability | `imagetools inspect` shows both |
| Signing (cosign) and SBOMs (syft) | Prove who built it and what is inside; CKS supply-chain topics | `cks/supply-chain/versions.env` pins the tools |
| Admission enforcement | A policy that rejects images without a digest or signature (ImagePolicyWebhook, Kyverno, ValidatingAdmissionPolicy) | the variant below |

## Break it and redo

```bash
cks/supply-chain/01-pin-image-digest/reset.sh
cks/supply-chain/01-pin-image-digest/setup.sh
cks/supply-chain/01-pin-image-digest/verify.sh
```

Variant: write a ValidatingAdmissionPolicy (CEL) that rejects Deployments in `cks-sc-01` whose images lack `@sha256:`, and prove it rejects `nginx:1.27.3` (API version for your cluster not checked).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same idea as pinning Terraform module versions and provider hashes in a lock file: the code you reviewed is the code that runs. In a landing zone, pair it with ECR immutable tags, image scanning on push, and an admission rule so pinning is enforced, not just recommended.

## Sources

- Kubernetes docs "Images" (digests) and "Validating Admission Policy", Sigstore cosign docs: not opened this cycle, not checked.
