# 08. CRDs and custom resources (and what an operator adds)

Lab: kind-cka
Status: not run

## Scenario

"Understand CRDs, install and configure operators" is in the CKA curriculum (verified 2026-12-01). Install the `Backup` CRD in `crd.yaml`, read its fields with `kubectl explain`, create Backup `nightly` in `cka-ca-08` (`schedule: "0 2 * * *"`, `retentionDays: 7`, `target: data`), and show the schema rejects `retentionDays: 0`. No controller runs, so nothing is actually backed up; that gap is the lesson.

```bash
cka/cluster-admin/08-crd-custom-resource/setup.sh
```

## Solution

```bash
kubectl apply -f cka/cluster-admin/08-crd-custom-resource/crd.yaml
kubectl get crd backups.lab.example.com
kubectl api-resources --api-group=lab.example.com        # backups, short name bk
kubectl explain backup.spec
cat <<EOF | kubectl -n cka-ca-08 apply -f -
apiVersion: lab.example.com/v1
kind: Backup
metadata:
  name: nightly
spec:
  schedule: "0 2 * * *"
  retentionDays: 7
  target: data
EOF
kubectl -n cka-ca-08 get bk                               # SCHEDULE and RETENTION columns
# rejected by the schema:
kubectl -n cka-ca-08 apply --dry-run=server -f - <<EOF
apiVersion: lab.example.com/v1
kind: Backup
metadata: {name: invalid}
spec: {schedule: "0 2 * * *", retentionDays: 0}
EOF
```

## Explanation

| Part | What it does | How to check |
| --- | --- | --- |
| CRD | Teaches the API server a new resource type. Cluster scoped, named `<plural>.<group>` | `kubectl get crd` |
| `scope: Namespaced` | Objects live in namespaces, like Pods | `api-resources` NAMESPACED column |
| `versions[].served`, `storage` | Which versions the API serves, and which one is stored in etcd | `get crd -o yaml` |
| `openAPIV3Schema` | Validation. `required`, `minimum`, `type` are enforced at create time | bad objects are rejected |
| `additionalPrinterColumns` | Extra columns in `kubectl get` | `get bk` |
| Custom resource | Just data in etcd until something acts on it | `get bk -o yaml` |
| Operator (controller) | A pod that watches these objects and makes the real world match (here: would run the backups) | `kubectl get deploy -A` for the operator |

Installing an operator on the exam is usually `kubectl apply -f <url>` or `helm install`, then creating its custom resource. The pattern is always: CRDs, controller, then your CR.

## Break it and redo

```bash
cka/cluster-admin/08-crd-custom-resource/reset.sh
cka/cluster-admin/08-crd-custom-resource/setup.sh
cka/cluster-admin/08-crd-custom-resource/verify.sh   # after your attempt
```

Variant: delete the CRD while `nightly` exists, and see that every Backup object goes with it. Then explain why removing a CRD in production is a change that needs approval.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A CRD plus an operator is how platform teams offer self-service: a team writes a small `Backup` or `Database` object, and the platform's controller builds the real thing with guardrails baked in. It is the cluster version of a Service Catalog product or an account-vending request: a narrow, validated interface in front of a lot of infrastructure.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
