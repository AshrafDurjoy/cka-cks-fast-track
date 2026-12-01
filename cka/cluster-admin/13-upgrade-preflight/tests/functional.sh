#!/usr/bin/env bash
# Functional for B85 on the M1: copy the real static pod manifests from the kubeadm lab control plane (labs/kubeadm, started with up.sh)
# and scan them for target 1.37. A stock kubeadm control plane uses hostPath volumes only, so the expected result is clean. Then plant
# a Secret reference in a copy of one manifest and check the scan catches it. The cluster is only read. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SSH="$ROOT/labs/kubeadm/ssh.sh"
fail() { echo "FAIL: $1" >&2; exit 1; }
OUT="$(mktemp -d "${TMPDIR:-/tmp}/preflight.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/static"
for f in etcd kube-apiserver kube-controller-manager kube-scheduler; do
  "$SSH" k8s-cp -- sudo cat "/etc/kubernetes/manifests/$f.yaml" > "$OUT/static/$f.yaml" 2>/dev/null || fail "cannot read $f.yaml on k8s-cp (is the kubeadm lab up?)"
done
python3 "$HERE/preflight.py" --static-pods "$OUT/static" --target 1.37 > "$OUT/real.txt" || fail "a stock control plane should have no API references: $(cat "$OUT/real.txt")"
python3 - "$OUT/static/kube-scheduler.yaml" <<'PY'
import sys, yaml
p = sys.argv[1]
d = yaml.safe_load(open(p))
d["spec"].setdefault("volumes", []).append({"name": "planted", "secret": {"secretName": "planted-secret"}})
yaml.safe_dump(d, open(p, "w"))
PY
if python3 "$HERE/preflight.py" --static-pods "$OUT/static" --target 1.37 > "$OUT/planted.txt"; then fail "the planted Secret reference was not caught"; fi
grep -q 'Secret/planted-secret' "$OUT/planted.txt" || fail "the finding does not name the planted Secret"
echo "PASS: a stock kubeadm control plane is clean for 1.37, and a planted Secret reference is caught"
