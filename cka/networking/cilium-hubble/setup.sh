#!/usr/bin/env bash
# Breaks DNS for the client pod with an egress policy that forgets port 53. Needs the kind cluster "cilium" with
# Cilium installed (install.sh). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cilium}"
kc apply -f "$HERE/workloads.yaml" >/dev/null
kc -n cilium-lab rollout status deploy/web deploy/client --timeout=180s
kc apply -f "$HERE/policy-broken.yaml"
echo "Policy applied. From the client, 'wget -qO- -T 5 http://web' should now fail. Find out why with Hubble."
