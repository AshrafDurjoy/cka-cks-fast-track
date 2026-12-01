#!/usr/bin/env bash
# Status: not run
set -euo pipefail
# shellcheck source=SCRIPTDIR/../../../lib/common.sh
source "$(dirname "$0")/../../../lib/common.sh"
NS=cka-net-11

ensure_ns "$NS"
kc -n "$NS" apply -f - <<YAML
apiVersion: v1
kind: ConfigMap
metadata:
  name: acme-dns-config
data:
  Corefile: |
    acme.internal:1053 {
        hosts {
            10.20.30.40 db.acme.internal
        }
        log
        errors
    }
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: acme-dns
spec:
  replicas: 1
  selector:
    matchLabels:
      app: acme-dns
  template:
    metadata:
      labels:
        app: acme-dns
    spec:
      containers:
        - name: coredns
          image: registry.k8s.io/coredns/coredns:v1.11.3
          args: ["-conf", "/etc/coredns/Corefile"]
          ports:
            - containerPort: 1053
              protocol: UDP
            - containerPort: 1053
              protocol: TCP
          volumeMounts:
            - name: config
              mountPath: /etc/coredns
      volumes:
        - name: config
          configMap:
            name: acme-dns-config
---
apiVersion: v1
kind: Service
metadata:
  name: acme-dns
spec:
  selector:
    app: acme-dns
  ports:
    - name: dns
      port: 53
      targetPort: 1053
      protocol: UDP
    - name: dns-tcp
      port: 53
      targetPort: 1053
      protocol: TCP
---
apiVersion: v1
kind: Pod
metadata:
  name: dnsutils
spec:
  containers:
    - name: dnsutils
      image: registry.k8s.io/e2e-test-images/jessie-dnsutils:1.3
      command: ["sleep", "86400"]
YAML
kc -n "$NS" rollout status deploy/acme-dns --timeout=180s
kc -n "$NS" wait --for=condition=Ready pod/dnsutils --timeout=180s
echo "Setup done. acme-dns ClusterIP: $(kc -n "$NS" get svc acme-dns -o jsonpath='{.spec.clusterIP}')"
