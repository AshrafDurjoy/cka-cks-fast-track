# Acceptance and test map: B83 certificate watch

Status: unit, integration and performance run on the build laptop. The functional test needs the kubeadm lab (two Lima VMs) and runs the real `kubeadm certs check-expiration`. Nothing here ran against a real cluster.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | kubeadm parsing, cert-manager parsing, levels, thresholds, report, exit codes (20) | `python3 cka/cluster-admin/11-cert-watch/tests/test_cert_watch.py` | Build laptop | Pass |
| Integration | Both fixtures at a fixed time, exit codes, clock moved forward, bad input refused | `cka/cluster-admin/11-cert-watch/tests/integration.sh` | Build laptop | Pass |
| Functional | Real kubeadm output through the checker, clean today, warns 340 days on | `cka/cluster-admin/11-cert-watch/tests/functional.sh` | M1 (kubeadm lab) | Not run |
| End to end | Integration, then functional | `cka/cluster-admin/11-cert-watch/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 20,000 certificates assessed in under 1 s (fake data) | `test_cert_watch.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a kubeadm report with one expired and one 7-day certificate | you run the checker | EXPIRED and CRITICAL lines, exit 2, and the renew hint | `python3 cka/cluster-admin/11-cert-watch/cert_watch.py kubeadm --now 2026-12-01T21:30:00Z < cka/cluster-admin/11-cert-watch/fake/kubeadm-check-expiration.txt` |
| 2 | cert-manager certificates, one not Ready and one past its renewal time | you run the checker | both are warnings with the reason, healthy ones are not listed | `... certmanager --now 2026-12-01T21:30:00Z < .../fake/certificates.json` |
| 3 | an interviewer asks "kubectl says x509 certificate has expired, what now?" | you answer in 3 minutes | `kubeadm certs check-expiration` on a control plane node, `kubeadm certs renew all`, restart the static pods, replace `admin.conf`, check kubelet certificates on the workers | spoken |
| 4 | an interviewer asks "how do you stop that happening again?" | you answer in 2 minutes | a scheduled report with an alert on the exit code, cert-manager for service certificates, regular upgrades | spoken |

Not checked: the `kubeadm certs check-expiration` column layout and the cert-manager status field names (memory), the one-year lifetime and failure symptoms (snippets, pages not opened), and that kubeadm upgrades renew certificates (snippets).
