# 05. Add a user with a client certificate and RBAC

Lab: kind-cka (also works on kubeadm-lab with `KUBE_CONTEXT=kubeadm-lab`)
Status: not run

## Scenario

Create user `jane`: a private key and CSR, a Kubernetes `CertificateSigningRequest` that you approve, a kubeconfig with the issued certificate, and RBAC so she can only get, list and watch pods in `cka-ca-05`. Key, cert and kubeconfig stay in this folder and are ignored by git.

```bash
cka/cluster-admin/05-user-csr-rbac/setup.sh
```

## Solution

```bash
cd cka/cluster-admin/05-user-csr-rbac
openssl genrsa -out jane.key 2048
openssl req -new -key jane.key -subj "/CN=jane" -out jane.csr
cat <<EOF | kubectl apply -f -
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: jane
spec:
  request: $(base64 < jane.csr | tr -d '\n')
  signerName: kubernetes.io/kube-apiserver-client
  usages: ["client auth"]
EOF
kubectl certificate approve jane
kubectl get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt
kubectl -n cka-ca-05 create role pod-reader --verb=get,list,watch --resource=pods
kubectl -n cka-ca-05 create rolebinding jane-pod-reader --role=pod-reader --user=jane
kubectl config set-credentials jane --client-certificate=jane.crt --client-key=jane.key --embed-certs=true
kubectl config set-context jane --cluster=kind-cka --user=jane --namespace=cka-ca-05
kubectl --context jane get pods               # works
kubectl --context jane delete pod sample      # Forbidden
```

`solution.sh` writes a separate `jane.kubeconfig` so your own kubeconfig stays clean.

## Explanation

| Part | What it does | How to check |
| --- | --- | --- |
| `CN=jane` | The certificate's Common Name becomes the Kubernetes user name. `O=` would become a group | `kubectl auth whoami` |
| `CertificateSigningRequest` | Asks the cluster CA to sign. `request` is the base64 PEM CSR | `kubectl get csr` |
| `signerName: kubernetes.io/kube-apiserver-client` | The built-in signer for client certificates the API server trusts | `describe csr` |
| `usages: ["client auth"]` | What the cert may be used for | same |
| `certificate approve` | An admin decision. Issued cert appears in `status.certificate` | CONDITION Approved,Issued |
| `--user=jane` on the RoleBinding | Binds a user, not a service account | `describe rolebinding` |
| Kubernetes has no user objects | Users exist only as names in certificates or tokens from an identity provider | `kubectl get users` fails |

You cannot revoke one client certificate in Kubernetes; you remove its RBAC and wait for it to expire. Keep `expirationSeconds` short, and use an identity provider (OIDC) for real people.

## Break it and redo

```bash
cka/cluster-admin/05-user-csr-rbac/reset.sh
cka/cluster-admin/05-user-csr-rbac/setup.sh
cka/cluster-admin/05-user-csr-rbac/verify.sh   # after your attempt
```

Variant: add `O=readers` to the CSR subject and bind the Role to group `readers` instead of user `jane`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is why platform teams map Kubernetes access to the identity provider rather than issuing certificates: on EKS, access entries or the aws-auth mapping turn IAM Identity Center roles into Kubernetes groups, and RBAC binds the groups. A hand-made certificate is like a long-lived IAM access key: easy to issue, impossible to revoke cleanly.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
