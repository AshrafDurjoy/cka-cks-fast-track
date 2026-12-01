#!/usr/bin/env bash
# Helpers for CKS scenarios that run on the kubeadm lab. Source it after lib/common.sh, do not run it.
# Status: not run.
#
# Contract assumed from labs/kubeadm/ (written by another author):
#   labs/kubeadm/ssh.sh <node> -- <cmd...>
#   runs <cmd...> on the Lima VM as the default user, keeps argument boundaries and forwards stdin.
#   Nodes: k8s-cp (control plane), k8s-w1 (worker). Kubernetes node names match the VM names.
#   kubeconfig ~/.kube/kubeadm-lab.config, context kubeadm-lab.

CKS_LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CKS_REPO_ROOT="$(cd "$CKS_LAB_DIR/../.." && pwd)"
# KUBEADM_CONTEXT, not KUBE_CONTEXT, so an exported kind-cks context never leaks into kubeadm scenarios.
export KUBE_CONTEXT="${KUBEADM_CONTEXT:-kubeadm-lab}"
export KUBECONFIG="${KUBEADM_KUBECONFIG:-$HOME/.kube/kubeadm-lab.config}"
LAB_SSH="${LAB_SSH:-$CKS_REPO_ROOT/labs/kubeadm/ssh.sh}"
CP_NODE="${CP_NODE:-k8s-cp}"
WORKER_NODE="${WORKER_NODE:-k8s-w1}"
APISERVER_MANIFEST=/etc/kubernetes/manifests/kube-apiserver.yaml
KUBELET_CONFIG=/var/lib/kubelet/config.yaml
# Backups live outside /etc/kubernetes/manifests on purpose: the kubelet runs every file in that
# directory as a static pod, so a backup copy there starts a second apiserver.
CKS_BACKUP_ROOT=/var/lib/cks-lab

# on <node> <cmd...> runs a command on a lab VM.
on() {
  local node=$1
  shift
  "$LAB_SSH" "$node" -- "$@"
}

require_kubeadm_lab() {
  [[ -x "$LAB_SSH" ]] || { echo "missing $LAB_SSH, build the kubeadm lab first (labs/kubeadm/)" >&2; exit 1; }
  [[ -f "$KUBECONFIG" ]] || { echo "missing $KUBECONFIG, build the kubeadm lab first" >&2; exit 1; }
}

# backup_once <node> <file> <scenario> copies a file once, so re-running setup keeps the original.
backup_once() {
  local node=$1 file=$2 scenario=$3
  on "$node" sudo mkdir -p "$CKS_BACKUP_ROOT/$scenario"
  on "$node" sudo cp -n "$file" "$CKS_BACKUP_ROOT/$scenario/$(basename "$file")"
}

# restore_backup <node> <file> <scenario> puts the original back if a backup exists.
restore_backup() {
  local node=$1 file=$2 scenario=$3
  local src
  src="$CKS_BACKUP_ROOT/$scenario/$(basename "$file")"
  if on "$node" sudo test -f "$src"; then
    on "$node" sudo cp "$src" "$file"
  fi
}

# Small YAML editor run on the node with python3 + PyYAML (present on Ubuntu cloud images
# because cloud-init depends on it). Writes through a hidden temp file and an atomic rename so
# the kubelet never reads a half written static pod manifest.
_CKS_YAML_PY=$(cat <<'PY'
import os, sys, yaml
path, op, args = sys.argv[1], sys.argv[2], sys.argv[3:]
with open(path) as f:
    doc = yaml.safe_load(f) or {}

def save():
    mode = os.stat(path).st_mode & 0o777
    tmp = os.path.join(os.path.dirname(path), "." + os.path.basename(path) + ".tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(doc, f, default_flow_style=False, sort_keys=False)
    os.chmod(tmp, mode)
    os.replace(tmp, path)

def container():
    return doc["spec"]["containers"][0]

def match(arg, name):
    return arg == "--" + name or arg.startswith("--" + name + "=")

if op == "get-flag":
    for a in container()["command"]:
        if match(a, args[0]):
            print(a.split("=", 1)[1] if "=" in a else "true")
    sys.exit(0)
elif op == "set-flag":
    name, value = args
    cmd = container()["command"]
    new = "--%s=%s" % (name, value)
    for i, a in enumerate(cmd):
        if match(a, name):
            cmd[i] = new
            break
    else:
        cmd.append(new)
elif op == "del-flag":
    c = container()
    c["command"] = [a for a in c["command"] if not match(a, args[0])]
elif op == "add-mount":
    name, host, mount = args
    c = container()
    mounts = c.setdefault("volumeMounts", [])
    if not any(m.get("name") == name for m in mounts):
        mounts.append({"mountPath": mount, "name": name, "readOnly": True})
    vols = doc["spec"].setdefault("volumes", [])
    if not any(v.get("name") == name for v in vols):
        vols.append({"hostPath": {"path": host, "type": "DirectoryOrCreate"}, "name": name})
elif op in ("get", "set", "del"):
    keys = args[0].split(".")
    node = doc
    for k in keys[:-1]:
        if not isinstance(node.get(k), dict):
            if op == "get":
                sys.exit(0)
            node[k] = {}
        node = node[k]
    last = keys[-1]
    if op == "get":
        if last in node:
            v = node[last]
            print(str(v).lower() if isinstance(v, bool) else v)
        sys.exit(0)
    if op == "set":
        node[last] = yaml.safe_load(args[1])
    else:
        node.pop(last, None)
else:
    sys.exit("unknown op " + op)
save()
PY
)

# yaml_edit <node> <file> <op> [args...]
#   ops for static pod manifests: get-flag NAME | set-flag NAME VALUE | del-flag NAME | add-mount NAME HOSTPATH MOUNTPATH
#   ops for plain YAML (kubelet config): get a.b.c | set a.b.c VALUE | del a.b.c
yaml_edit() {
  local node=$1 file=$2
  shift 2
  on "$node" sudo python3 - "$file" "$@" <<<"$_CKS_YAML_PY"
}

apiserver() {
  yaml_edit "$CP_NODE" "$APISERVER_MANIFEST" "$@"
}

kubelet_config() {
  local node=$1
  shift
  yaml_edit "$node" "$KUBELET_CONFIG" "$@"
}

restart_kubelet() {
  on "$1" sudo systemctl restart kubelet
  wait_for 120 on "$1" systemctl is-active --quiet kubelet
}

# wait_apiserver waits for the kubelet to notice a manifest change (it re-reads the directory
# about every 20 seconds) and for the new apiserver to report ready.
wait_apiserver() {
  sleep 25
  if ! wait_for 300 kc get --raw /readyz; then
    echo "apiserver not ready after 5 minutes. Debug on $CP_NODE:" >&2
    echo "  sudo crictl ps -a | grep kube-apiserver; sudo ls /var/log/pods/ | grep apiserver" >&2
    return 1
  fi
}

# rerun_job <namespace> <job> <manifest> re-runs a Job from a manifest and prints its logs.
rerun_job() {
  local ns=$1 job=$2 manifest=$3
  kc -n "$ns" delete job "$job" --ignore-not-found --wait=true >/dev/null
  kc -n "$ns" apply -f "$manifest" >/dev/null
  kc -n "$ns" wait --for=condition=complete "job/$job" --timeout=300s >/dev/null || return 1
  kc -n "$ns" logs "job/$job"
}
