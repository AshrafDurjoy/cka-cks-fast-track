#!/usr/bin/env bash
N="${CLUSTER:-cka}-worker2"
kubectl label node "$N" accelerator- >/dev/null 2>&1 || true
kubectl taint node "$N" accelerator- >/dev/null 2>&1 || true
