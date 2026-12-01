#!/usr/bin/env bash
# Delete the kind cluster `cks`. Keeps cks/_lab/audit-logs unless PURGE_LOGS=1. Status: not run.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$LAB_DIR/../.." && pwd)"
# shellcheck source-path=SCRIPTDIR source=../../labs/versions.env
source "$REPO_ROOT/labs/versions.env"
CLUSTER_NAME=cks

command -v kind >/dev/null || { echo "missing kind on PATH" >&2; exit 1; }

if kind get clusters 2>/dev/null | grep -qx "$CLUSTER_NAME"; then
  kind delete cluster --name "$CLUSTER_NAME"
else
  echo "cluster $CLUSTER_NAME does not exist"
fi

if [[ "${PURGE_LOGS:-0}" == "1" ]]; then
  rm -rf "${LAB_DIR:?}/audit-logs"
  echo "removed $LAB_DIR/audit-logs"
fi
