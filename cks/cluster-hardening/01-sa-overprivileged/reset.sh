#!/usr/bin/env bash
# Deletes the namespace and the cluster-wide binding. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
kc delete clusterrolebinding cks-ch-01-app-admin --ignore-not-found
kc delete ns cks-ch-01 --ignore-not-found
