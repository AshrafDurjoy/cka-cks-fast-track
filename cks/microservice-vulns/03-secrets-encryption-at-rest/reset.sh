#!/usr/bin/env bash
# Safely turns encryption off: identity first, rewrite all secrets, then remove the flag. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
WORK="$(dirname "$0")/work"
MANIFEST=/etc/kubernetes/manifests/kube-apiserver.yaml
mkdir -p "$WORK"

if cp_exec grep -q -- '--encryption-provider-config=/etc/kubernetes/enc/enc.yaml' "$MANIFEST"; then
  # shellcheck disable=SC2016
  KEY=$(cp_exec awk '/secret:/ {print $2; exit}' /etc/kubernetes/enc/enc.yaml)
  # 1. identity first: reads still work with key1, writes are plain.
  cp_exec_i sh -c 'umask 077 && cat > /etc/kubernetes/enc/enc.yaml' <<EOF
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources: ["secrets"]
    providers:
      - identity: {}
      - aescbc:
          keys:
            - name: key1
              secret: $KEY
EOF
  restart_apiserver
  # 2. rewrite everything in plain text
  kc get secrets -A -o json | kc replace -f - >/dev/null
  # 3. remove the flag, mount and volume added by solution.sh
  cp_exec cat "$MANIFEST" | awk '
    $0 == "    - --encryption-provider-config=/etc/kubernetes/enc/enc.yaml" { next }
    $0 == "    - mountPath: /etc/kubernetes/enc" { skip = 2; next }
    skip > 0 { skip--; next }
    $0 == "  - hostPath:" { held = $0; next }
    held != "" {
      if ($0 == "      path: /etc/kubernetes/enc") { held = ""; skip = 2; next }
      print held; held = ""
    }
    { print }
  ' > "$WORK/kube-apiserver.yaml"
  cp_exec_i sh -c "cat > /etc/kubernetes/kube-apiserver.yaml.new && mv /etc/kubernetes/kube-apiserver.yaml.new $MANIFEST" < "$WORK/kube-apiserver.yaml"
  wait_apiserver
  cp_exec rm -rf /etc/kubernetes/enc
fi
kc delete ns cks-mv-03 --ignore-not-found --wait=true
rm -rf "$WORK"
echo "Encryption at rest removed and secrets rewritten in plain form."
