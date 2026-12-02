# 13. Upgrade preflight: removed APIs and the v1.37 static pod rule

Lab: kubeadm lab (`labs/kubeadm`) for the functional test. Status: unit and integration tested on fixture YAML; the cluster scripts are not run. Facts marked "not checked" are from search snippets or memory.

Two things break upgrades quietly. Manifests that use an API version the new release no longer serves, and, from Kubernetes v1.37, static pods that reference API objects.

## What changed in v1.37 (search snippets, pages not opened)

Kubernetes v1.37 ("Garhwal") shipped on 26 August 2026. Upgrade summaries say static pods can no longer reference Secrets or ConfigMaps, and that the `PreventStaticPodAPIReferences` feature gate that allowed it was removed. They also mention kube-dns being deprecated and a change in SELinux volume labelling. Audit the files in `/etc/kubernetes/manifests` before you upgrade.

## Files

| File | What it does |
| --- | --- |
| `preflight.py` | Scans a directory of manifests for API versions removed by a target version (`--manifests`), and a directory of static pod manifests for references to Secrets, ConfigMaps, PersistentVolumeClaims, ServiceAccounts and image pull Secrets (`--static-pods`, only for target 1.37 or later). |
| `fake/` | Manifests with removed APIs, a static pod with a Secret and ConfigMap, and a kubeadm-shaped clean static pod. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
python3 cka/cluster-admin/13-upgrade-preflight/preflight.py --manifests ./manifests --target 1.37
# on a control plane node, as a user who can read the files:
python3 preflight.py --static-pods /etc/kubernetes/manifests --target 1.37
```

Exit 1 when it finds something. The removed-API table is from memory of the Kubernetes Deprecated API Migration Guide (not opened, not compared), so check any surprising result against the guide. Custom resources with a beta version (Kueue, MetalLB and so on) are never flagged.

## What to do with a finding

| Finding | Fix |
| --- | --- |
| a removed API version | change `apiVersion` and fix any renamed fields, then re-apply and check with `kubectl convert` or a diff; for PodSecurityPolicy move to Pod Security Admission |
| a Secret or ConfigMap in a static pod | put the file on the node and mount it with a `hostPath` volume (kubeadm does this for certificates), or run it as a normal workload instead |

## Limits

- It reads files. What a live cluster is still calling shows up in the API server metric for deprecated API requests or in a tool such as pluto, not here.
- Helm charts and Kustomize bases need rendering first (`helm template`, `kubectl kustomize`), then scan the output.
- Only the references named in the snippets are certain for v1.37. The extra kinds this tool flags (PVC, ServiceAccount, image pull Secret) are a cautious reading.
