#!/usr/bin/env bash
# Namespace plus an empty work/ folder for your overlay; the base is in ./base. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
NS=cka-ca-07

ensure_ns "$NS"
mkdir -p "$HERE/work/overlays/prod"
cat <<EOF
Task: write $HERE/work/overlays/prod/kustomization.yaml on top of ../../../base so that it
- deploys into namespace $NS with name prefix prod-
- sets 3 replicas and adds label env=prod
- patches the container memory request to 128Mi
Then apply it with kubectl apply -k.
EOF
