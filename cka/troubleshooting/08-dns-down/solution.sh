#!/usr/bin/env bash
# Reference fix: scale CoreDNS back up. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"

kc -n kube-system get deploy coredns
kc -n kube-system scale deploy coredns --replicas=2
kc -n kube-system rollout status deploy/coredns --timeout=120s
