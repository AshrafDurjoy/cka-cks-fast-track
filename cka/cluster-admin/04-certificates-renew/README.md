# 04. Check certificate expiry and renew the API server certificate

Lab: kubeadm
Status: not run

## Scenario

On `k8s-cp`, save the expiry date of every kubeadm-managed certificate to `/root/cert-expiry.txt`, renew only the API server certificate, and make the running API server pick it up.

```bash
cka/cluster-admin/04-certificates-renew/setup.sh
```

## Solution

```bash
labs/kubeadm/ssh.sh k8s-cp -- bash
kubeadm certs check-expiration | tee /root/cert-expiry.txt
kubeadm certs renew apiserver
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -dates      # notBefore is now
mv /etc/kubernetes/manifests/kube-apiserver.yaml /root/                # kubelet stops the pod
sleep 20
mv /root/kube-apiserver.yaml /etc/kubernetes/manifests/                 # kubelet starts it with the new cert
exit
kubectl --context kubeadm-lab get --raw /readyz
```

## Explanation

| Item | What it is | How to check |
| --- | --- | --- |
| `/etc/kubernetes/pki/` | kubeadm's CA and component certificates | `ls` |
| `ca.crt` | Cluster CA, valid 10 years by default (not checked) | `kubeadm certs check-expiration` CA section |
| Leaf certs (`apiserver.crt`, `apiserver-kubelet-client.crt`, front-proxy, etcd) | Valid 1 year by default; renewed by every `kubeadm upgrade apply` (not checked) | same report |
| `kubeadm certs renew <name>` | Re-signs one certificate with the existing CA. `all` renews every one | `openssl x509 -noout -dates` |
| Restart needed | Static pods read certs at start. Moving the manifest out and back makes the kubelet restart the pod | `crictl ps` shows a new container ID |
| `admin.conf` | Embeds a client cert too. Renewing it means copying the new file to your kubeconfig | `kubeadm certs check-expiration` lists `admin.conf` |
| `openssl x509 -noout -text` | Shows SANs, issuer and dates. SANs explain "certificate is valid for X, not Y" errors | read the output |

Kubelet client certificates rotate on their own by default (`rotateCertificates: true`, not checked). Expired control-plane certificates are a top cause of "the cluster died after a year".

## Break it and redo

```bash
cka/cluster-admin/04-certificates-renew/reset.sh
cka/cluster-admin/04-certificates-renew/setup.sh
cka/cluster-admin/04-certificates-renew/verify.sh   # after your attempt
```

Variant: read the SANs of `apiserver.crt` with `openssl x509 -noout -text | grep -A1 "Subject Alternative Name"` and explain why `127.0.0.1` is in the list on this lab (`up.sh` adds it).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Certificate expiry is an operational risk register item in any estate: ACM handles public certs, but private CAs, IAM Roles Anywhere trust anchors and VPN certificates all need an owner, a report and an alert before expiry. A monthly `check-expiration` report is the Kubernetes line in that register.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
