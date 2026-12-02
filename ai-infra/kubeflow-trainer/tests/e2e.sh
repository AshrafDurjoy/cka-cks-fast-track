#!/usr/bin/env bash
# End to end on kind: install Trainer and Kueue (pinned), create the namespace and quota, the queues and
# the training script ConfigMap, then run verify.sh (held, then completed). The runtime must mount the
# ConfigMap at /code; adding that is a runtime patch (Trainer "Runtime Patches" guide), not checked.
# Needs network and the PyTorch image (arm64 build not checked). Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
# shellcheck source=../../../lib/common.sh
source "$ROOT/lib/common.sh"
"$HERE/install.sh"
kc apply -f "$HERE/quota.yaml" >/dev/null
kc apply --server-side -f "$HERE/kueue.yaml" >/dev/null
trap 'kc delete ns trainer-lab --ignore-not-found --wait=false >/dev/null' EXIT
kc -n trainer-lab create configmap train-code --from-file="$ROOT/ai-infra/training/ddp_train.py" \
  --dry-run=client -o yaml | kc apply -f - >/dev/null
"$HERE/verify.sh"
