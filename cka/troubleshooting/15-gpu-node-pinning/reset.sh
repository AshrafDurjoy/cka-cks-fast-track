#!/usr/bin/env bash
# Removes the node label and taint, then the namespace. Cluster scope. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
GPU_NODE="${GPU_NODE:-cka-worker2}"

kc label node "$GPU_NODE" accelerator- >/dev/null 2>&1 || true
kc taint node "$GPU_NODE" accelerator- >/dev/null 2>&1 || true
kc delete ns cka-ts-15 --ignore-not-found
