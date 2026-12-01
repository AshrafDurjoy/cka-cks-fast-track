# CKS lab

Lab: kind-cks and kubeadm
Status: not run

Two labs back the CKS track. Most scenarios run on the kind cluster `cks`. Anything that needs a real host (kubelet config, AppArmor, seccomp files on disk, apiserver flags you edit by hand, kube-bench against real binaries, kubeadm upgrade, host packages and services) runs on the kubeadm lab.

| Lab | Name | Context | Used for |
| --- | --- | --- | --- |
| kind | `cks` | `kind-cks` | NetworkPolicy, RBAC, ServiceAccounts, Ingress TLS, Pod Security, audit logs |
| kubeadm | Lima VMs `k8s-cp`, `k8s-w1` | `kubeadm-lab` (kubeconfig `~/.kube/kubeadm-lab.config`) | kube-bench, kubelet and apiserver hardening, AppArmor, seccomp, host minimisation, upgrade |

## Files

| File | What it is |
| --- | --- |
| `kind-cks.yaml` | kind config: 1 control plane, 2 workers, audit logging, admission config, ingress ports 8081 and 8444 |
| `audit-policy.yaml` | Audit policy mounted into the apiserver |
| `admission-config.yaml` | AdmissionConfiguration (PodSecurity defaults now, ImagePolicyWebhook later) |
| `up.sh` / `down.sh` | Create and delete the kind cluster. Node image comes from `labs/versions.env` |
| `kubeadm.sh` | Helpers sourced by kubeadm scenarios: `on <node> <cmd>`, YAML edits on the node, backups, waits |
| `tests/cks-lab.bats` | Static checks always, live checks with `LAB_LIVE=1` |

## Bring it up

```bash
# Status: not run
colima start --cpu 6 --memory 12 --disk 80      # values from labs/versions.env
cks/_lab/up.sh
kubectl --context kind-cks get nodes
docker exec cks-control-plane ls -l /var/log/kubernetes/audit
tail -n 2 cks/_lab/audit-logs/audit.log          # same file, seen from the laptop
bats cks/_lab/tests/cks-lab.bats
LAB_LIVE=1 bats cks/_lab/tests/cks-lab.bats
```

Tear down with `cks/_lab/down.sh`. Add `PURGE_LOGS=1` to also delete `cks/_lab/audit-logs/` (gitignored).

## How the kind config works

`kubeadmConfigPatches` are merged into the kubeadm config that kind generates. Two patches:

- `InitConfiguration.nodeRegistration.kubeletExtraArgs.node-labels: ingress-ready=true` labels the control plane so the ingress-nginx kind manifest schedules its controller there. The controller binds host ports 80 and 443 on that node.
- `ClusterConfiguration.apiServer.extraArgs` adds apiserver flags:
  - `audit-policy-file`: which events to record and at what level. Without it, auditing is off.
  - `audit-log-path`: where to write JSON lines. Setting it turns on the log backend.
  - `audit-log-maxage`, `audit-log-maxbackup`, `audit-log-maxsize`: rotation (days, files, MB). Without rotation the node disk fills.
  - `admission-control-config-file`: per plugin configuration for admission plugins. Holds PodSecurity defaults now.
  - `enable-admission-plugins: NodeRestriction`: kubeadm already enables it. Listed so it is visible and so you can see what removing it looks like.
- `apiServer.extraVolumes` mounts node paths into the apiserver static pod. The apiserver runs in its own container, so a file on the node is invisible to it until mounted. This is the step people forget in the exam.

`extraMounts` is the other hop: laptop path into the kind node container. So each file travels laptop -> node container (extraMounts) -> apiserver pod (extraVolumes).

`extraPortMappings` maps laptop 8081 to node port 80 and 8444 to 443. The cka cluster uses 8080, so both clusters can run together.

The patches are unversioned on purpose. kind generates kubeadm v1beta3 config for Kubernetes up to 1.35 and v1beta4 for 1.36+, and kind v0.32+ translates map style `extraArgs` to the v1beta4 list style (snippet only, kind v0.32.0 release notes).

## Audit policy in one paragraph

Rules are checked top to bottom and the first match wins. Levels: `None` (drop), `Metadata` (who, what, when, no bodies), `Request` (plus request body), `RequestResponse` (plus response body). Secrets and tokens are `Metadata` only, so secret values never land in the log. RBAC writes are `RequestResponse` because they are rare and you want the full before and after. Exec, attach and port-forward are `Metadata` so you can answer "who opened a shell in which pod".

Useful queries (`jq` on the laptop):

```bash
# Status: not run
jq -c 'select(.objectRef.subresource=="exec") | {user:.user.username, imp:.impersonatedUser.username, ns:.objectRef.namespace, pod:.objectRef.name, ts:.requestReceivedTimestamp}' cks/_lab/audit-logs/audit.log
jq -c 'select(.objectRef.apiGroup=="rbac.authorization.k8s.io" and .verb!="get" and .verb!="list" and .verb!="watch") | {user:.user.username, verb, res:.objectRef.resource, name:.objectRef.name}' cks/_lab/audit-logs/audit.log
```

## Admission config

PodSecurity defaults apply to namespaces with no `pod-security.kubernetes.io/*` labels: enforce `privileged` (nothing blocked), audit `restricted`, warn `baseline`. Scenarios turn on enforcement per namespace with labels, which is how the exam asks for it. To add a plugin later (ImagePolicyWebhook), add it to `admission-config.yaml`, copy any extra file into the node with `docker cp <file> cks-control-plane:/etc/kubernetes/policies/`, add the plugin to `enable-admission-plugins`, and recreate the cluster.

## kubeadm lab contract

Built by `labs/kubeadm/`. CKS scenarios source `cks/_lab/kubeadm.sh`, which assumes:

- `labs/kubeadm/ssh.sh <node> -- <cmd...>` runs a command on the VM, keeps argument boundaries and forwards stdin.
- Node names in Kubernetes are `k8s-cp` and `k8s-w1`.
- Ubuntu with `python3` and PyYAML (used to edit static pod manifests and kubelet config safely).
- Packages from `pkgs.k8s.io` with the apt source in `/etc/apt/sources.list.d/kubernetes.list`.

Override with `CP_NODE`, `WORKER_NODE`, `KUBEADM_CONTEXT`, `KUBEADM_KUBECONFIG`, `LAB_SSH`. kubeadm scenarios ignore `KUBE_CONTEXT` on purpose so an exported `kind-cks` never points them at the wrong cluster.

Scenario backups on the nodes live in `/var/lib/cks-lab/<scenario>/`, never inside `/etc/kubernetes/manifests/` (the kubelet starts every file in that directory as a static pod).

## Known risks

- NetworkPolicy enforcement depends on the CNI. Recent kind releases ship kindnet with NetworkPolicy support (not run, check your kind version). If the netpol scenarios pass with no policy applied, your CNI is not enforcing: recreate with `networking.disableDefaultCNI: true` and install Calico.
- The `audit-logs` mount needs a writable Colima mount of your home directory (Colima default). If the apiserver fails to start, remove that extraMount; the log stays inside the node container.

## Cloud Foundation tie-back

This is the cluster version of a landing zone baseline. The audit policy plus log path is CloudTrail with an organisation trail: decide what to record, where it goes, how long it stays. Logging secrets at `Metadata` only is the same call as never putting secret values in CloudTrail data events or log groups. The admission config is the guardrail layer, like SCPs attached at the root OU: defaults that every new namespace (account) gets before anyone deploys into it.
