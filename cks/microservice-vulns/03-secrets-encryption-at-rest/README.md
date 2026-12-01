# 03. Encrypt Secrets at rest and re-encrypt the old ones

Lab: kind-cks
Status: not run

## Scenario

Secrets in the `cks` cluster are stored in etcd as plain protobuf. Anyone with an etcd backup or etcd client certs can read them. Namespace `cks-mv-03` already holds a Secret `db-creds` with the value `S3cr3t-Plain-Text`.

Your task:

1. Configure the API server to encrypt Secrets at rest with `aescbc` (key name `key1`), config file `/etc/kubernetes/enc/enc.yaml` on the control plane node.
2. Make sure existing Secrets, not only new ones, are encrypted.
3. Prove it by reading the raw etcd value with `etcdctl`.

This scenario changes the API server. Run `reset.sh` when done; it decrypts everything before removing the config.

## Solution

```bash
# Status: not run
# 1. Key: 32 random bytes, base64. Never commit it.
KEY=$(head -c 32 /dev/urandom | base64)

# 2. Write the EncryptionConfiguration on the node
docker exec -i cks-control-plane sh -c 'mkdir -p /etc/kubernetes/enc && cat > /etc/kubernetes/enc/enc.yaml && chmod 600 /etc/kubernetes/enc/enc.yaml' <<EOF
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources: ["secrets"]
    providers:
      - aescbc:
          keys:
            - name: key1
              secret: $KEY
      - identity: {}
EOF

# 3. Edit /etc/kubernetes/manifests/kube-apiserver.yaml inside the node (solution.sh does it with awk):
#    - --encryption-provider-config=/etc/kubernetes/enc/enc.yaml        (under command)
#    volumeMounts: {mountPath: /etc/kubernetes/enc, name: enc, readOnly: true}
#    volumes:      {name: enc, hostPath: {path: /etc/kubernetes/enc, type: DirectoryOrCreate}}
# The kubelet sees the manifest change and restarts the API server.

# 4. Rewrite every Secret so it is stored with the new first provider
kubectl --context kind-cks get secrets -A -o json | kubectl --context kind-cks replace -f -

# 5. Check the raw value in etcd
kubectl --context kind-cks -n kube-system exec etcd-cks-control-plane -- etcdctl \
  --endpoints=https://127.0.0.1:2379 --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt --key=/etc/kubernetes/pki/etcd/server.key \
  get /registry/secrets/cks-mv-03/db-creds | strings | head -3
# Expect: k8s:enc:aescbc:v1:key1 followed by ciphertext. No "S3cr3t-Plain-Text".
```

## Explanation

EncryptionConfiguration fields:

| Field | Meaning |
| --- | --- |
| `apiVersion: apiserver.config.k8s.io/v1`, `kind: EncryptionConfiguration` | The file format the API server reads at startup. |
| `resources[].resources: ["secrets"]` | Which resource types this block covers. You can add `configmaps` or custom resources. |
| `providers` (ordered list) | The first provider encrypts every write. All providers are tried, in order, on read. |
| `aescbc.keys[].name: key1` | Key name. It is written into the stored value as `k8s:enc:aescbc:v1:key1:` so the API server knows which key to use on read. |
| `aescbc.keys[].secret` | Base64 of a 32 byte key (AES-256). |
| `identity: {}` | No encryption. Listed last so data written before encryption (plain) can still be read. |

Provider choice. `aescbc` and `secretbox` (XSalsa20 and Poly1305) both keep the key in the file on the control plane disk, so they protect etcd backups and etcd disk theft, not a root user on the control plane. The upstream docs say `secretbox` is preferred over `aescbc` for new local-key setups, and `kms` v2 (envelope encryption with an external KMS) is the strong option for production. The exam asks for `aescbc` or `secretbox`; the steps are identical except the provider key.

API server flag and mounts:

| Item | Why |
| --- | --- |
| `--encryption-provider-config=/etc/kubernetes/enc/enc.yaml` | Tells the API server to load the file. Without it the file is ignored. |
| `volumeMounts` and `volumes` (hostPath) | The API server runs in a container. The node file is invisible to it unless mounted. A missing mount is the most common reason the API server will not start. |

If the API server does not come back: `docker exec cks-control-plane crictl ps -a --name kube-apiserver` then `crictl logs <id>`. Typical errors: wrong path, YAML indent, key not 16/24/32 bytes.

Why `get ... | replace -f -`: encryption happens on write. Old Secrets stay plain until written again. `replace` writes every object back unchanged, so the API server re-stores each with the first provider. The same command is used for key rotation: add `key2` first, restart, replace all, then remove `key1`.

`etcdctl get /registry/secrets/<ns>/<name>`: reads the raw stored bytes, bypassing the API server. Plain Secrets show the value in clear inside the protobuf. Encrypted ones start with `k8s:enc:aescbc:v1:key1:`. The etcd image in kind ships `etcdctl` but no `hexdump`, so pipe to `strings` on the laptop. The certs are the etcd server certs on the node; any etcd client cert works.

Turning it off safely (`reset.sh` does this): put `identity` first, restart, `replace` all Secrets so they are written plain, then remove the flag. Removing the flag first makes every encrypted Secret unreadable.

## Break it and redo

```bash
# Status: not run
./reset.sh && ./setup.sh
# Stopwatch. Write the config by hand, edit the manifest with vi inside the node:
#   docker exec -it cks-control-plane bash
./verify.sh
```

Target: under 10 minutes. Common breakage to practise recovering from: forget the volume mount, then debug with `crictl`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the Kubernetes version of KMS customer managed keys on EBS and S3. In a landing zone you enforce encryption with an SCP that denies `ec2:CreateVolume` without encryption or `s3:PutObject` without the CMK, and you turn on EBS default encryption per account in the vending baseline. On EKS the equivalent is the cluster `encryptionConfig` with a KMS key ARN (the `kms` v2 provider under the hood), which a Terraform module should set by default. The `replace` step is the same lesson as enabling S3 default encryption: it only applies to new writes, so old objects need a batch copy. Key rotation (`key2` first, then rewrite, then drop `key1`) matches KMS rotation thinking. Encrypting etcd protects backups the same way encrypted EBS snapshots do when shared across accounts.

## Sources

- Kubernetes docs "Pod Security Standards", "Encrypting Confidential Data at Rest", "Secrets" and multi-tenancy pages (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
