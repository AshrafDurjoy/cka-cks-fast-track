#!/usr/bin/env bash
SA=system:serviceaccount:s10:app
[ "$(kubectl auth can-i list pods -n s10 --as=$SA)" = "yes" ] || exit 1
# least privilege: must NOT be able to delete
[ "$(kubectl auth can-i delete pods -n s10 --as=$SA)" = "no" ]
