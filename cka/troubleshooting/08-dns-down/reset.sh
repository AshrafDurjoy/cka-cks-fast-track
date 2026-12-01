#!/usr/bin/env bash
# Restores CoreDNS to 2 replicas and deletes the scenario namespace. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"

kc -n kube-system scale deploy coredns --replicas=2
kc -n kube-system rollout status deploy/coredns --timeout=120s || true
kc delete ns cka-ts-08 --ignore-not-found
