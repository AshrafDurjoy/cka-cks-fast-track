#!/usr/bin/env bash
# Reference solution for scenario 03. Turns on aescbc encryption for secrets. Status: not run.
set -euo pipefail
# shellcheck source=/dev/null
source "$(dirname "$0")/../../../lib/common.sh"
# shellcheck source=/dev/null
source "$(dirname "$0")/../_domain.sh"
export KUBE_CONTEXT=${KUBE_CONTEXT:-kind-cks}
WORK="$(dirname "$0")/work"
MANIFEST=/etc/kubernetes/manifests/kube-apiserver.yaml
mkdir -p "$WORK"

# Keep the existing key if a previous run created one, so old ciphertext stays readable.
if cp_exec test -f /etc/kubernetes/enc/enc.yaml; then
  # shellcheck disable=SC2016
  KEY=$(cp_exec awk '/secret:/ {print $2; exit}' /etc/kubernetes/enc/enc.yaml)
else
  KEY=$(head -c 32 /dev/urandom | base64)
fi

cp_exec_i sh -c 'mkdir -p /etc/kubernetes/enc && umask 077 && cat > /etc/kubernetes/enc/enc.yaml' <<EOF
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources: ["secrets"]
    providers:
      - aescbc:
          keys:
            - name: key1
              secret: $KEY
      - identity: {}
EOF

if cp_exec grep -q -- '--encryption-provider-config=' "$MANIFEST"; then
  echo "Flag already present, restarting the API server to reload the file."
  restart_apiserver
else
  cp_exec cp "$MANIFEST" /root/kube-apiserver.yaml.before-mv03
  cp_exec cat "$MANIFEST" | awk '
    { print }
    /^    - kube-apiserver$/ { print "    - --encryption-provider-config=/etc/kubernetes/enc/enc.yaml" }
    /^    volumeMounts:$/    { print "    - mountPath: /etc/kubernetes/enc"; print "      name: enc"; print "      readOnly: true" }
    /^  volumes:$/           { print "  - hostPath:"; print "      path: /etc/kubernetes/enc"; print "      type: DirectoryOrCreate"; print "    name: enc" }
  ' > "$WORK/kube-apiserver.yaml"
  grep -q -- '--encryption-provider-config=' "$WORK/kube-apiserver.yaml" || fail "could not find '    - kube-apiserver' in the manifest; edit it by hand"
  cp_exec_i sh -c "cat > /etc/kubernetes/kube-apiserver.yaml.new && mv /etc/kubernetes/kube-apiserver.yaml.new $MANIFEST" < "$WORK/kube-apiserver.yaml"
  wait_apiserver
fi
wait_for 120 bash -c "kubectl --context '$KUBE_CONTEXT' -n kube-system get pod kube-apiserver-$KIND_CP -o jsonpath='{.spec.containers[0].command}' | grep -q encryption-provider-config" \
  || fail "API server did not pick up the flag"

# Rewrite every existing secret so it is stored with the first provider (aescbc).
kc get secrets -A -o json | kc replace -f - >/dev/null
echo "All secrets rewritten."
