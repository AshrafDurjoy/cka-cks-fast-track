#!/usr/bin/env bash
# Functional: a probe pod with the sandbox's security settings really runs under gVisor, has no
# service account token, resolves DNS, and cannot reach the internet. gVisor's dmesg banner text is
# from memory, not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../lib/common.sh
source "$HERE/../../lib/common.sh"
NS=agent-sandbox
kc apply -f - >/dev/null <<'EOF'
apiVersion: v1
kind: Pod
metadata: {name: probe, namespace: agent-sandbox}
spec:
  runtimeClassName: gvisor
  automountServiceAccountToken: false
  securityContext: {runAsNonRoot: true, runAsUser: 10001, seccompProfile: {type: RuntimeDefault}}
  containers:
    - name: c
      image: busybox:1.36.1
      command: ["sleep", "600"]
      securityContext: {allowPrivilegeEscalation: false, readOnlyRootFilesystem: true, capabilities: {drop: ["ALL"]}}
      resources: {limits: {cpu: 200m, memory: 64Mi}}
EOF
trap 'kc -n "$NS" delete pod probe --ignore-not-found --wait=false >/dev/null' EXIT
kc -n "$NS" wait --for=condition=Ready pod/probe --timeout=120s >/dev/null || fail "probe not Ready (is runsc installed?)"
ex() { kc -n "$NS" exec probe -- "$@"; }

ex dmesg 2>/dev/null | grep -qi gvisor || fail "dmesg does not show gVisor: not sandboxed"
if ex test -e /var/run/secrets/kubernetes.io/serviceaccount/token; then fail "service account token is mounted"; fi
ex nslookup kubernetes.default.svc.cluster.local >/dev/null 2>&1 || fail "DNS blocked (allow-dns policy missing?)"
if ex wget -q -T 5 -O /dev/null http://1.1.1.1 2>/dev/null; then fail "egress to the internet is open"; fi
pass "probe runs under gVisor, no token, DNS only"
