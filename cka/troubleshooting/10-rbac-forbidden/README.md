# 10 RBAC: service account is forbidden

Task (exam style): the app in namespace `s10` runs as service account `app`. It must list pods in its own namespace and nothing more.

Find it:
```bash
kubectl auth can-i list pods -n s10 --as=system:serviceaccount:s10:app   # no
kubectl -n s10 get role,rolebinding
```
Fix (reference):
```bash
kubectl -n s10 create role pod-reader --verb=get,list,watch --resource=pods
kubectl -n s10 create rolebinding app-pod-reader --role=pod-reader --serviceaccount=s10:app
```
Explain: a Role lists what is allowed (verbs on resources) inside one namespace. A RoleBinding gives that Role to a subject. Service accounts are named `system:serviceaccount:<ns>:<name>` when you test with `--as`. ClusterRole plus ClusterRoleBinding would work too, but grants every namespace. The check also proves you did not grant `delete`.

Real-world tie: the same least-privilege thinking as an SCP or permission set. Allow the action, scope it tight, test the deny.
