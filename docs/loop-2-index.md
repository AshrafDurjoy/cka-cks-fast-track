# Second build loop: B73 to B95 (what was added, and what still needs your Mac)

Status: written 2026-12-01 between 21:37 and about 23:30 UTC on the work Mac, all commits local. Each item has unit and integration tests that ran offline and passed (run `make offline` to repeat). The functional and end to end scripts need a cluster or VMs and were NOT run. Every fact marked "not checked" in an item's README came from a search snippet, memory, or a page that returned only its menu.

| Item | Where | What it is | Offline levels | Needs the M1 for | Memory on the M1 (estimate, not measured) |
| --- | --- | --- | --- | --- | --- |
| B73 | `observability/incident-evidence/` | copy events, state and logs before they expire, then draft a postmortem | unit, integration, performance | functional on kind (reuses `cka/troubleshooting/05`) | kind, 6 GB VM |
| B74 | `cka/networking/cilium-hubble/` | explain Hubble drops, fix an egress policy that blocks DNS | unit, integration, performance | kind with Cilium, Hubble | kind plus Cilium, 8 GB VM |
| B75 | `cka/cluster-admin/10-drain-pdb-readiness/` | find what blocks a drain: PDBs, overlaps, unready pods, do-not-disrupt, bare pods (B80) | unit, integration, performance | functional on kind (two workers) | kind, 8 GB VM |
| B76 | `terraform/drift/` | sort a Terraform plan into drift, change and danger; scheduled workflow template | unit, integration with a live offline plan, performance | functional with the local provider download | none |
| B77 | `observability/slo-sim/` | burn-rate maths, alert simulator, rule generator | unit, integration, performance | Prometheus load check | kind plus kube-prometheus-stack, 8 to 10 GB VM |
| B78 | `linux/deep/07-memory-accounting/` | working set vs cache vs OOM; a lab with two pods | unit, integration, performance | functional on kind | kind, 6 GB VM |
| B79 | `gitops/argocd-hooks/` | lint Argo CD hooks, waves and self-heal; a fix-the-YAML lesson | unit, integration, functional (no cluster), performance | optional server dry run | none |
| B81 | `cka/networking/12-ingress-to-gateway/` | audit ingress-nginx annotations and convert the simple subset to Gateway API | unit, integration, performance | server dry run against the Gateway API CRDs | kind, 6 GB VM |
| B82 | `cka/networking/13-dns-fanout/` | cost of ndots and search domains in queries | unit, integration, performance | read a real pod's resolv.conf | kind, 6 GB VM |
| B83 | `cka/cluster-admin/11-cert-watch/` | rank certificate expiry from kubeadm and cert-manager | unit, integration, performance | real `kubeadm certs check-expiration` | kubeadm lab, 2 Lima VMs (8 GiB), stop Colima first |
| B84 | `cka/cluster-admin/12-etcd-nospace/` | etcd NOSPACE alarm: read sizes, print recovery order | unit, integration, performance | real etcd status in the kubeadm lab | kubeadm lab, 8 GiB |
| B85 | `cka/cluster-admin/13-upgrade-preflight/` | removed APIs and the v1.37 static pod rule | unit, integration, performance | real static pods from the kubeadm lab | kubeadm lab, 8 GiB |
| B86 | `cka/troubleshooting/16-kubectl-debug/` | ephemeral containers and pod copies | unit, integration (flags checked against this machine's kubectl) | setup, verify, solution on kind | kind, 6 GB VM |
| B87 | `ai-infra/image-pull/` | model of eager, lazy and cached image pulls and upgrade cost | unit, integration, performance | calibration against a real `docker pull` | Colima, 8 GB VM |
| B88 | `finops/rightsizing/` | requests and limits from usage percentiles | unit, integration, performance | needs real metrics (Prometheus) | none |
| B89 | `cka/workloads/10-who-dies/` | who dies: preemption, eviction, the OOM killer | unit, integration, performance | check the oom_score_adj formula on a real kubelet | kind, 6 GB VM |
| B90 | `cka/workloads/11-hpa-flapping/` | HPA simulator: flapping and stabilization windows | unit, integration, performance | none (lab 04 is the cluster exercise) | none |
| B91 | `observability/rule-lint/` | lint alert rules: raw counters, stale OOM reason, missing for, short ranges, unguarded division | unit, integration, functional, performance | e2e against live PrometheusRules | none for the tool |
| B92 | `cka/cluster-admin/14-kubelet-eviction/` | lint kubelet eviction settings, compute allocatable memory | unit, integration, functional, performance | e2e on a node (configz) | none for the tool |
| B93 | `cka/networking/14-dns-autoscaling/` | predict CoreDNS replicas from the autoscaler ConfigMap, lint it | unit, integration, functional, performance | e2e on a cluster with the ConfigMap (AKS) | none for the tool |
| B94 | `tools/helm4_check.py`, `docs/helm4.md` | find Helm 3 flags that change under Helm 4 in this repo | unit, CLI, performance, real scan of this repo | try Helm 4 on one install (not run) | none |
| B95 | `finops/vpa-sim/` | model how VPA picks requests (p50/p90/p95, 15% margin, floors, decay, OOM bump) | unit, integration, performance | compare with a real VPA on kind (not run) | small, VPA recommender only |

B80 is part of B75 (the checker also finds do-not-disrupt pods and bare pods).

## Order to run on the personal MacBook

1. `make offline` (about 90 seconds, no cluster). It should show no failures; 5 integration scripts from earlier items are skipped because they need a cluster.
2. Items marked "none" for memory: read the README, run the tool on the fixtures. B79 and B90 are the quickest to learn from.
3. kind labs, one cluster at a time (`docs/lab-run-order-16gb.md`): B73, B75, B78, B82, B86, B89, then B74 and B81 (each needs extra installs).
4. kubeadm VM labs last, with Colima stopped: B83, B84, B85.

## What I would not trust yet

- Anything that came from a snippet: the numbers and rules are listed per item as "not checked".
- The functional scripts: none was run. Expect to fix field names, pod names and version pins on the first run. Each script says what it assumes.
- The simulators (B77, B87, B90) and the model in B82: they check logic, not real timing. B87 and B89 ship a calibration step against the real thing.
- B64 is still open: it waits for Kubernetes 1.38 on 16 December.
