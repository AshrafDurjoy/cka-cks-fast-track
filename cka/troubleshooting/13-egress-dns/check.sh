#!/usr/bin/env bash
# Client must resolve the name AND reach web.
kubectl -n s13 run "client-$RANDOM" --rm -i --restart=Never --image=busybox:1.36 -- wget -qO- -T 3 http://web >/dev/null
