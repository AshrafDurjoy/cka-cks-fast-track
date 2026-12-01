#!/usr/bin/env bash
# Deletes the namespace, the Retained PVs left behind by class fast, and the class. Cluster scope. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-st-01

kc delete ns "$NS" --ignore-not-found
for pv in $(kc get pv -o jsonpath='{range .items[?(@.spec.storageClassName=="fast")]}{.metadata.name}{"\n"}{end}'); do
  kc delete pv "$pv" --ignore-not-found
done
kc delete storageclass fast --ignore-not-found
echo "Note: Retain means the data directory may still exist on the node. That is the point of Retain."
