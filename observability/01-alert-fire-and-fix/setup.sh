#!/usr/bin/env bash
# A Deployment that exits every 20 seconds, so PodRestartingOften fires after a few minutes. Status: not run.
# Needs observability/install.sh first.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../lib/common.sh
source "$(dirname "$0")/../../lib/common.sh"
NS=obs-01

kc -n monitoring get prometheusrule workload-health >/dev/null 2>&1 || fail "run observability/install.sh first"
rm -f "$(dirname "$0")/alert-fired.txt"
ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: flaky
spec:
  replicas: 1
  selector:
    matchLabels:
      app: flaky
  template:
    metadata:
      labels:
        app: flaky
    spec:
      containers:
        - name: flaky
          image: busybox:1.36.1
          command: ["sh", "-c", "echo up; sleep 20; echo 'fatal: lost connection to queue' >&2; exit 1"]
EOF
cat <<EOF
Task:
1. Wait until PodRestartingOften fires (about 5-8 minutes: 3 restarts, then the 2m 'for').
2. Save proof: python3 -m tools.python.promq --alerts > observability/01-alert-fire-and-fix/alert-fired.txt
3. Find the cause from the alert labels and logs, fix $NS/flaky so it runs forever.
EOF
