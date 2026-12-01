#!/usr/bin/env bash
# storageClassName cannot be changed on an existing PVC. Recreate it with a class that exists.
SC="$(kubectl get storageclass -o jsonpath='{.items[0].metadata.name}')"
kubectl -n s14 delete pod app --wait=true
kubectl -n s14 delete pvc data --wait=true
kubectl -n s14 apply -f - <<YAML
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data
spec:
  storageClassName: ${SC}
  accessModes: ["ReadWriteOnce"]
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: app
spec:
  containers:
    - name: app
      image: busybox:1.36
      command: ["sh", "-c", "echo ok > /data/f && sleep 3600"]
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: data
YAML
