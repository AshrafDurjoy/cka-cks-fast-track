#!/usr/bin/env bash
kubectl -n s06 run "client-$RANDOM" --rm -i --restart=Never --image=busybox:1.36 -- wget -qO- -T 3 http://web >/dev/null
