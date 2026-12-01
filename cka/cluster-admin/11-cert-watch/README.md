# 11. Certificate watch: find the expiry before it finds you

Lab: kubeadm lab (`labs/kubeadm`) for the functional test. Status: unit and integration tested on fixture text; the cluster scripts are not run. Facts marked "not checked" are from search snippets or memory.

kubeadm client certificates expire after one year (kubernetes.io page title and snippets, page not opened). When one does, `kubectl` answers `x509: certificate has expired or is not yet valid`, the controller-manager can lose its lease, and workers whose kubelet client certificate ran out go NotReady (search snippets). The outage is dated, so report it ahead of time. Lab `04-certificates-renew` shows how to check and renew by hand. This lesson adds the report and the exit code.

## Files

| File | What it does |
| --- | --- |
| `cert_watch.py` | Reads `kubeadm certs check-expiration` text or a list of cert-manager Certificates. Ranks by days left, flags cert-manager certificates that are not Ready or whose renewal time has passed, and exits 2 (expired or critical), 1 (warning) or 0. |
| `fake/` | A kubeadm output sample and a cert-manager list at a known date. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
kubeadm certs check-expiration | python3 cka/cluster-admin/11-cert-watch/cert_watch.py kubeadm
kubectl get certificates -A -o json | python3 cka/cluster-admin/11-cert-watch/cert_watch.py certmanager
python3 cka/cluster-admin/11-cert-watch/cert_watch.py kubeadm --critical-days 14 --warning-days 60 < check.txt
```

Levels: expired, critical (7 days or less), warning (30 days or less, or cert-manager not Ready, or renewal overdue, or no expiry known), ok. The days come from the EXPIRES column, not the RESIDUAL TIME column.

## What to do with each result

| Result | Meaning | Next step |
| --- | --- | --- |
| kubeadm row critical or warning | a client certificate expires soon | `kubeadm certs renew all` on each control plane node, restart the control plane static pods, copy the new `admin.conf` (lab 04 has the steps) |
| kubeadm row externally managed | kubeadm will not renew it | renew it in the system that issued it |
| a CA row warning | a CA near expiry | plan a rotation; a renew command is not enough |
| cert-manager not Ready | issuance or renewal is failing | `kubectl describe certificate`, then the issuer and the challenge |
| cert-manager renewal overdue | the renewal time passed and the certificate was not renewed | same, and check cert-manager logs |

Upgrading the control plane with kubeadm also renews these certificates, which is why clusters that upgrade every few months rarely meet this outage (snippets).

## Limits

- It parses text. A kubeadm version that changes the table breaks it, and the unit tests show which columns it needs.
- It does not read any Secret. For certificates outside cert-manager and kubeadm you need another source.
- Run it on a schedule (cron or a Kubernetes CronJob) and send the exit code to your alerting. That part is not built here.
