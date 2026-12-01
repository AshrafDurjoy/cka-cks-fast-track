# 08. Ingress with TLS from a self-signed certificate

Lab: kind-cka
Status: not run

Note: the community ingress-nginx controller used here was announced as retired on 11 Nov 2025 and its repository was archived in March 2026 (search snippets, pages not opened). This lab still teaches the Ingress API, which the exam covers, and a lab cluster that is deleted afterwards is not exposed. Do not copy this controller into a real cluster. For the move to Gateway API see `cka/networking/12-ingress-to-gateway/`.

## Scenario

`setup.sh` installs ingress-nginx (`controller-v1.12.1`, same as scenario 07), creates Service `secure` in `cka-net-08` (port 80, replies `secure-ok`) and generates a self-signed certificate and key for `secure.acme.local` with `openssl` into `./.work/tls.crt` and `./.work/tls.key` next to the scripts.

Task:

1. Create a TLS Secret `secure-tls` in `cka-net-08` from those two files.
2. Create Ingress `secure`, class `nginx`, host `secure.acme.local`, path `/` (Prefix) to `secure:80`, terminating TLS with `secure-tls`.

Lab assumption: the control plane maps host 8443 to container port 443 (`labs/kind-config.yaml`).

## Solution

```bash
# Status: not run
cd cka/networking/08-ingress-tls
kubectl -n cka-net-08 create secret tls secure-tls --cert=.work/tls.crt --key=.work/tls.key
kubectl -n cka-net-08 create ingress secure --class=nginx \
  --rule="secure.acme.local/*=secure:80,tls=secure-tls"
curl -sk --resolve secure.acme.local:8443:127.0.0.1 https://secure.acme.local:8443/    # from the Mac
curl -skv --resolve secure.acme.local:8443:127.0.0.1 https://secure.acme.local:8443/ 2>&1 | grep subject
```

Resulting Ingress:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: secure
  namespace: cka-net-08
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - secure.acme.local
      secretName: secure-tls
  rules:
    - host: secure.acme.local
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: secure
                port:
                  number: 80
```

## Explanation

The `openssl` command in `setup.sh`:

```bash
openssl req -x509 -nodes -newkey rsa:2048 -days 30 \
  -keyout tls.key -out tls.crt \
  -subj "/CN=secure.acme.local" -addext "subjectAltName=DNS:secure.acme.local"
```

- `req -x509`: produce a self-signed certificate instead of a signing request.
- `-nodes`: do not encrypt the private key (the controller must read it without a passphrase).
- `-newkey rsa:2048`: create a new 2048-bit RSA key at the same time.
- `-days 30`: validity.
- `-subj "/CN=..."`: subject without prompts. `-addext subjectAltName`: modern clients check SAN, not CN. Needs OpenSSL 1.1.1+ or a recent LibreSSL (macOS ships one that supports it).

Secret and Ingress:

- `kubectl create secret tls`: creates type `kubernetes.io/tls` with keys `tls.crt` and `tls.key`. The controller requires exactly these keys. A generic Secret with other key names is silently ignored and the controller serves its fake certificate.
- `,tls=secure-tls` on `--rule`: adds the `spec.tls` block for that host.
- `spec.tls[].hosts`: which SNI names use this certificate. Must match `rules[].host`, or the controller falls back to the default "Kubernetes Ingress Controller Fake Certificate".
- `spec.tls[].secretName`: Secret in the same namespace as the Ingress.
- ingress-nginx redirects HTTP to HTTPS with a 308 once TLS is configured for a host (`ssl-redirect` default true). Disable per Ingress with annotation `nginx.ingress.kubernetes.io/ssl-redirect: "false"`.
- `curl --resolve host:port:ip`: send SNI and Host for `secure.acme.local` while connecting to the given IP. `-k` skips trust checks because the cert is self-signed. `-v` prints the server certificate subject.

How to check:

```bash
# Status: not run
kubectl -n cka-net-08 get secret secure-tls -o jsonpath='{.type}{"\n"}'
kubectl -n cka-net-08 get secret secure-tls -o jsonpath='{.data.tls\.crt}' | base64 -d | openssl x509 -noout -subject -enddate
kubectl -n cka-net-08 describe ingress secure     # TLS: secure-tls terminates secure.acme.local
```

What `verify.sh` tests: Secret type, then from inside the cluster over HTTPS to the controller with SNI `secure.acme.local`: the certificate subject is `CN=secure.acme.local` (not the fake cert), the body is `secure-ok`, and plain HTTP returns 308.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-08 delete ingress secure
kubectl -n cka-net-08 delete secret secure-tls
./verify.sh  # FAIL
```

Break variant: create the Secret with `kubectl create secret generic secure-tls --from-file=cert=.work/tls.crt --from-file=key=.work/tls.key` and see the fake certificate served. Then fix and time it.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is an HTTPS listener on an ALB with an ACM certificate. The TLS Secret plays the role of the ACM certificate ARN on the listener, and `tls.hosts` is the SNI certificate list. In a landing zone you usually do not hand-roll certificates: ACM issues them with DNS validation in the Route 53 zone, and on Kubernetes cert-manager does the same with an issuer per environment. The failure mode is the same too: a wrong certificate key name or a host mismatch silently serves a default certificate, like an ALB listener whose default cert does not match the SNI. Also note the private key now sits in etcd. Treat that like ACM private CA exports: enable encryption at rest (CKS topic) and restrict `get secrets` with RBAC.

Note for the repo: `.work/` holds the generated key. It is deleted by `reset.sh`; keep `.work/` in `.gitignore`.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
