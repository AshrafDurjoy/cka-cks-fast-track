# 07. Kustomize: base and a prod overlay

Lab: kind-cka
Status: not run

## Scenario

`base/` holds a Deployment and Service called `web`. Write a prod overlay in `work/overlays/prod/` that puts everything in `cka-ca-07`, prefixes names with `prod-`, runs 3 replicas, adds label `env=prod`, and patches the memory request to `128Mi`. Apply only the overlay. Kustomize is built into kubectl (`kubectl kustomize`, `kubectl apply -k`).

```bash
cka/cluster-admin/07-kustomize-overlays/setup.sh
```

## Solution

`work/overlays/prod/kustomization.yaml`:

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: cka-ca-07
namePrefix: prod-
resources:
  - ../../../base
replicas:
  - name: web
    count: 3
labels:
  - pairs:
      env: prod
patches:
  - path: memory.yaml
```

`work/overlays/prod/memory.yaml` is a partial Deployment named `web` with `resources.requests.memory: 128Mi` (see `solution.sh`).

```bash
kubectl kustomize cka/cluster-admin/07-kustomize-overlays/work/overlays/prod     # review first
kubectl apply -k cka/cluster-admin/07-kustomize-overlays/work/overlays/prod
kubectl -n cka-ca-07 get deploy,svc --show-labels
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `resources` | Files or other kustomizations to include. An overlay points at the base | `kubectl kustomize` output |
| `namespace` | Sets `metadata.namespace` on every object | output |
| `namePrefix` | Renames objects and fixes references (the Service selector still works) | `prod-web` |
| `replicas` | Overrides replica counts by name, without a patch | output |
| `labels` with `pairs` | Adds labels; `includeSelectors: true` (used in the base) also adds them to selectors | output |
| `patches` with a strategic-merge file | Merges a partial object into the matching one by kind and name | output |
| `images` | Overrides image names or tags without patching (try it in the variant) | output |

Patches match on the **base** name (`web`), not the prefixed one. Selectors are immutable on a live Deployment, so changing selector labels later means deleting it first.

## Break it and redo

```bash
cka/cluster-admin/07-kustomize-overlays/reset.sh
cka/cluster-admin/07-kustomize-overlays/setup.sh
cka/cluster-admin/07-kustomize-overlays/verify.sh   # after your attempt
```

Variant: add a `staging` overlay with `images: [{name: nginx, newTag: "1.27.4"}]` and one replica, and diff the two renders.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Base plus overlays is the same pattern as one Terraform module with per-account tfvars, or a CfCT/landing-zone customisation with an OU-specific parameter file. Keep the base boring and shared; make every environment difference visible in a small overlay that a reviewer can read in one screen.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
