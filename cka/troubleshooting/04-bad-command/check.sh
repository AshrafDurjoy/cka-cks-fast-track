#!/usr/bin/env bash
kubectl -n s04 rollout status deploy/web --timeout="${CHECK_TIMEOUT:-60}s"
