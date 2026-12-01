#!/usr/bin/env bash
# Empty namespace; the task is to create the ConfigMap, Secret and pod. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-wl-05

ensure_ns "$NS"
cat <<EOF
Task in $NS:
1. ConfigMap app-config with key mode=prod.
2. Secret db-creds with key password=changeme-demo (a demo value, not a real secret).
3. Pod app, image busybox:1.36.1, command: sleep infinity.
   - env APP_MODE from app-config key mode
   - secret db-creds mounted read-only at /etc/app/creds (file /etc/app/creds/password)
   - the password must not appear in any environment variable
EOF
