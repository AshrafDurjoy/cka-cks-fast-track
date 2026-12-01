#!/usr/bin/env bash
docker exec "${CLUSTER:-cka}-worker" systemctl stop kubelet
kubectl wait --for=condition=Ready=false "node/${CLUSTER:-cka}-worker" --timeout=120s
