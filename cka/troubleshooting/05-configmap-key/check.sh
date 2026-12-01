#!/usr/bin/env bash
kubectl -n s05 wait --for=condition=Ready pod/app --timeout="${CHECK_TIMEOUT:-60}s"
