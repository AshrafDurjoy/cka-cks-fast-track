#!/usr/bin/env bash
kubectl -n s14 wait --for=condition=Ready pod/app --timeout="${CHECK_TIMEOUT:-90}s" || exit 1
[ "$(kubectl -n s14 get pvc data -o jsonpath='{.status.phase}')" = "Bound" ]
