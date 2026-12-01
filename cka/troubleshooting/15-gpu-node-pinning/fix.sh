#!/usr/bin/env bash
N="${CLUSTER:-cka}-worker2"
kubectl label node "$N" accelerator=gpu --overwrite
kubectl taint node "$N" accelerator=gpu:NoSchedule --overwrite
