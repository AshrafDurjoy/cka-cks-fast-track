#!/usr/bin/env bash
# Applies the fixed policy: the same rules plus egress to kube-dns on port 53. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
export KUBE_CONTEXT="${KUBE_CONTEXT:-kind-cilium}"
kc apply -f "$HERE/policy-fixed.yaml"
