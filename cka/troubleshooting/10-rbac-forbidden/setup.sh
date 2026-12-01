#!/usr/bin/env bash
# Namespace plus a service account with no permissions. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-ts-10

ensure_ns "$NS"
kc -n "$NS" create serviceaccount app --dry-run=client -o yaml | kc -n "$NS" apply -f -
echo "Task: service account $NS/app must get, list and watch pods in $NS, and nothing else."
