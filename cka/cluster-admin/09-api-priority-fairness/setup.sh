#!/usr/bin/env bash
# Starts the noisy client in cka-ca-09. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-09

ensure_ns "$NS"
kc apply -f "$HERE/noisy.yaml" >/dev/null
cat <<EOF
Task:
1. Pods of ServiceAccount noisy in $NS are flooding the API server with LIST calls.
2. Create PriorityLevelConfiguration noisy-low: type Limited, nominalConcurrencyShares 5,
   lendablePercent 0, and queue (do not reject) excess requests.
3. Create FlowSchema noisy that sends requests from system:serviceaccount:$NS:noisy to noisy-low,
   with matchingPrecedence 500 (so it wins before the built-in service-accounts schema) and
   distinguisherMethod ByUser.
4. Prove it: the noisy SA's requests are classified to noisy-low, and kubectl get --raw /readyz still answers fast.
Hint: kubectl get flowschemas,prioritylevelconfigurations; kubectl get --raw /metrics | grep apiserver_flowcontrol
EOF
