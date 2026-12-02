#!/usr/bin/env bash
# Two pods with the same kind of limit and very different memory. Lab: kind-cka. Status: not run.
#   grower: holds about 60 MB of application memory in a shell variable, with a 64Mi limit, so it is OOM killed in a loop.
#   filler: writes a 100 MB file, so the group shows a lot of page cache, with a 128Mi limit, and nothing is wrong.
# Task: use snapshot.sh and memstat.py to tell which pod has a real problem, then fix it without touching the other pod.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
# shellcheck source=../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=lnx-deep-07

ensure_ns "$NS"
kc apply -n "$NS" -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: grower
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sh", "-c", "x=$(head -c 60000000 /dev/zero | tr '\\0' x); echo holding ${#x} bytes; sleep 3600"]
      resources:
        requests: {memory: 32Mi}
        limits: {memory: 64Mi}
---
apiVersion: v1
kind: Pod
metadata:
  name: filler
spec:
  containers:
    - name: app
      image: busybox:1.36.1
      command: ["sh", "-c", "dd if=/dev/zero of=/tmp/cache bs=1M count=100 2>/dev/null; echo wrote the file; sleep 3600"]
      resources:
        requests: {memory: 32Mi}
        limits: {memory: 128Mi}
EOF
kc -n "$NS" wait --for=condition=Ready pod/filler --timeout=90s >/dev/null
echo "Pods applied. Watch: kubectl -n $NS get pods -w   (grower should show OOMKilled)"
echo "Then: $(dirname "$0")/snapshot.sh filler /tmp/filler-mem && python3 $(dirname "$0")/memstat.py /tmp/filler-mem"
