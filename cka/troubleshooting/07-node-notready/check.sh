#!/usr/bin/env bash
kubectl wait --for=condition=Ready "node/${CLUSTER:-cka}-worker" --timeout="${CHECK_TIMEOUT:-60}s"
