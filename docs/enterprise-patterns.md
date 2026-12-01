# Enterprise patterns: public sources and a work checklist

Status: not checked. The repos and docs below are well-known public sources, named from memory; open each one and check it still exists and is current before relying on it. Nothing in this repo comes from any employer.

## Part 1: public sources per lesson

Learn the enterprise pattern from these, the same way as every lesson: run the working example, read every line, explain it, then rebuild it here.

| Lesson in this repo | Public source to study | What to take from it |
| --- | --- | --- |
| `terraform/eks-lab` | `terraform-aws-modules/terraform-aws-eks` (examples folder); `aws-ia/terraform-aws-eks-blueprints` | Module inputs, managed node groups, add-ons, how examples are laid out |
| `terraform/modules/ai-guardrails` | AWS Organizations SCP examples in the AWS docs; `aws-samples` SCP collections | Statement structure, condition keys, testing denies in a sandbox OU |
| `gitops/github-oidc` | GitHub docs "Configuring OpenID Connect in Amazon Web Services"; `aws-actions/configure-aws-credentials` README | Trust policy `sub` patterns for branches, pull requests and environments |
| `gitops/github-actions` | `hashicorp/setup-terraform` README; HashiCorp "Automate Terraform with GitHub Actions" tutorial | Plan on PR, apply reviewed plan, comment the plan |
| `gitops/argocd` | `argoproj/argocd-example-apps`; Argo CD docs "Cluster bootstrapping" (app of apps) | App-of-apps layout, sync policies, ApplicationSets |
| `observability/` | `prometheus-community/helm-charts` (kube-prometheus-stack values); `prometheus-operator/kube-prometheus` | Default rules and dashboards, how PrometheusRules are organised |
| `observability/slo` | Google SRE Workbook, "Alerting on SLOs" chapter (free online); `slok/sloth` | Multiwindow burn-rate alerts, generating SLO rules from a spec |
| `observability/rollouts` | `argoproj/argo-rollouts` examples and docs "Analysis" | Canary steps, AnalysisTemplates with Prometheus |
| `security/` | Kubernetes docs "Pod Security Standards"; EKS Best Practices Guide (security section); `aquasecurity/trivy-action` README | Restricted profile fields, IRSA and Pod Identity, CI scan gates |
| `ai-infra/` | `ggml-org/llama.cpp` server docs; `vllm-project/vllm` deployment docs; `kubernetes-sigs/lws` and `kserve/kserve` examples | Serving flags, OpenAI-compatible API, Kubernetes deployment patterns |
| `gpu/` | `NVIDIA/gpu-operator` docs; `NVIDIA/dcgm-exporter`; `kubernetes-sigs/kueue` examples | Device plugin, time-slicing and MIG, GPU metrics, quotas |
| `cka/`, `cks/` | Kubernetes docs task pages (allowed in the exam); `kubernetes/website` | Exact commands the exam expects |

How to use a source:
1. Clone it on the personal Mac, find one example close to the lesson.
2. Run it (sandbox, budget alarm first) and note what is enterprise-grade about it: pinning, tests, naming, module boundaries, docs.
3. Rebuild the idea in this repo in your own code. Note the source in the lesson README under "Sources". Copy short snippets only where the licence allows, and keep the licence notice.

## Part 2: work checklist (keep the filled copy on the work laptop only)

Use these questions at work to compare your employer's patterns with what you learned. Write answers on the work machine. Do not copy names, code, account IDs or answers into this repo or any personal device. What you bring back is only the generic lesson ("our pipelines plan on PR and apply on merge with an approval gate"), which is public knowledge anyway.

| Area | Questions to answer at work |
| --- | --- |
| Terraform | How are modules versioned and consumed? What tests run before merge? How is state stored and locked? |
| CI/CD | Plan on PR? Who approves applies? How do pipelines get cloud credentials? |
| Guardrails | Which preventive controls exist (SCPs, permission boundaries)? Which detective ones? How are exceptions recorded? |
| Kubernetes (if used) | Who owns clusters? How are namespaces, RBAC and quotas given to teams? Which admission policies run? |
| Observability | What is alerted on, symptoms or causes? Are there SLOs? Where do runbooks live? |
| Incidents | What does a post-incident review contain? How are actions tracked? |
| AI platform | Which model services are allowed? How are regions, logging and data boundaries enforced? |
| Cost | How is spend allocated to teams? Which tags are mandatory and enforced? |

Turn each answer into an interview story you can tell in your own words with numbers you are allowed to share, in `docs/cv-outline.md`, and check with your employer's policy on what you may say about internal work.
