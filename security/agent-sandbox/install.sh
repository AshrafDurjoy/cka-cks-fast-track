#!/usr/bin/env bash
# Installs gVisor into every kind node (arm64 binaries, containerd runtime "runsc") and the Agent Sandbox
# controller (core and extensions manifests). Refuses to run until versions.env is pinned.
# Download URLs, containerd config path and manifest names from memory, not checked. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=versions.env
source "$HERE/versions.env"
CTX="${KUBE_CONTEXT:-kind-cka}"
CLUSTER="${KIND_CLUSTER:-cka}"
for v in AGENT_SANDBOX_VERSION GVISOR_RELEASE; do
  [[ -n "${!v:-}" ]] || { echo "Pin $v in security/agent-sandbox/versions.env first." >&2; exit 1; }
done
# shellcheck source=../../lib/resources.sh
source "$(cd "$(dirname "$0")/../.." && pwd)/lib/resources.sh"
require_resources 4000 10 "agent sandbox (gVisor)" 4096
ARCH="$(uname -m)"; [[ "$ARCH" == arm64 ]] && ARCH=aarch64
BASE="https://storage.googleapis.com/gvisor/releases/release/${GVISOR_RELEASE}/${ARCH}"

for node in $(kind get nodes --name "$CLUSTER"); do
  echo "gVisor on $node"
  docker exec "$node" sh -c "
    set -e
    cd /usr/local/bin
    curl -fsSLO ${BASE}/runsc && curl -fsSLO ${BASE}/runsc.sha512
    curl -fsSLO ${BASE}/containerd-shim-runsc-v1 && curl -fsSLO ${BASE}/containerd-shim-runsc-v1.sha512
    sha512sum -c runsc.sha512 && sha512sum -c containerd-shim-runsc-v1.sha512
    chmod 0755 runsc containerd-shim-runsc-v1
    grep -q 'runtimes.runsc' /etc/containerd/config.toml || cat >> /etc/containerd/config.toml <<'EOF'
[plugins.\"io.containerd.grpc.v1.cri\".containerd.runtimes.runsc]
  runtime_type = \"io.containerd.runsc.v1\"
EOF
    systemctl restart containerd"
done

REL="https://github.com/kubernetes-sigs/agent-sandbox/releases/download/${AGENT_SANDBOX_VERSION}"
kubectl --context "$CTX" apply -f "$REL/manifest.yaml"
kubectl --context "$CTX" apply -f "$REL/extensions.yaml"
kubectl --context "$CTX" wait --for=condition=Ready pod -l app=agent-sandbox-controller \
  -n agent-sandbox-system --timeout=120s
kubectl --context "$CTX" apply -f "$HERE/manifests/"
echo "Installed. Run verify.sh, then tests/e2e.sh."
