# One entry point per step. Status: not run unless noted in docs/tracker.md.
SHELL := /usr/bin/env bash
.DEFAULT_GOAL := help

help: ## List targets
	@grep -E '^[a-z0-9-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-22s %s\n", $$1, $$2}'

bootstrap: ## Install tools from Brewfile (new laptop)
	brew bundle --file=Brewfile

test: ## Offline tests: unit tests, bats structure tests, shellcheck
	python3 -m unittest discover -s tools/tests -t .
	bash lib/tests/resources_test.sh
	bats labs/tests/lab.bats tests/scenarios.bats
	@if [ -d labs/kubeadm/tests ]; then bats labs/kubeadm/tests; fi
	@if [ -d cks/_lab/tests ]; then bats cks/_lab/tests; fi

offline: ## Every test that needs no cluster, registry or GPU (about 90 seconds); lists the skipped ones
	scripts/offline-regression.sh

PY ?= python3
ui: ## Course viewer on http://127.0.0.1:8501 (needs streamlit: pip install -r ui/requirements.txt)
	$(PY) -m streamlit run ui/app.py --server.address 127.0.0.1

ui-test: ## Viewer data tests plus page tests (page tests skip without streamlit)
	$(PY) -m unittest ui/tests/test_viewer_data.py ui/tests/test_app.py

lab-up: ## Step 1: start Colima and kind cluster cka
	labs/lab-up.sh

lab-down: ## Delete kind cluster cka
	labs/lab-down.sh

lab-rebuild: ## Step 1 done-check: rebuild from scratch, timed
	labs/lab-rebuild.sh

cks-up: ## kind cluster cks with audit logging
	cks/_lab/up.sh

kubeadm-up: ## Lima kubeadm lab (upgrade, etcd, kubelet, AppArmor, Falco)
	labs/kubeadm/up.sh

kubeadm-down:
	labs/kubeadm/down.sh

drill: ## Timed drill: make drill S=cka/troubleshooting/01-...
	python3 tools/drill.py run $(S)

next: ## Suggest the next scenario by exam weight: make next T=cka
	python3 tools/drill.py next --track $(or $(T),cka)

report: ## Progress table from docs/timings.csv
	python3 tools/drill.py report

ads: ## Step 0: count skills in market/ads/*.md
	python3 tools/adcount.py market/ads | tee market/counts.md

tf-check: ## fmt, validate, tflint and terraform test for every Terraform root (no apply)
	@for d in $$(find terraform -name '*.tf' -not -path '*/.terraform/*' -exec dirname {} \; | sort -u); do \
	  echo "== $$d"; terraform -chdir=$$d fmt -check && terraform -chdir=$$d init -backend=false -input=false >/dev/null && terraform -chdir=$$d validate && (cd $$d && tflint) && terraform -chdir=$$d test || exit 1; \
	done

p1-up: ## Portfolio 1 on kind: cluster, observability, Argo CD, llama.cpp
	portfolio/01-ai-ready-eks/p1.sh up

p1-demo: ## Portfolio 1: canary rollback demo and model benchmark (set ROLLOUTS_VERSION)
	portfolio/01-ai-ready-eks/p1.sh demo

p1-down: ## Portfolio 1: delete the kind cluster
	portfolio/01-ai-ready-eks/p1.sh down

p1-eks-up: ## Portfolio 1 on EKS (paid: budget alarm in terraform/eks-lab first)
	terraform -chdir=terraform/eks-lab init -input=false && terraform -chdir=terraform/eks-lab apply

p1-eks-down: ## Portfolio 1 on EKS: destroy everything
	terraform -chdir=terraform/eks-lab destroy

p2-test: ## Portfolio 2: fmt, validate and terraform test for the guardrails module
	terraform -chdir=terraform/modules/ai-guardrails fmt -check
	terraform -chdir=terraform/modules/ai-guardrails init -backend=false -input=false >/dev/null
	terraform -chdir=terraform/modules/ai-guardrails validate
	terraform -chdir=terraform/modules/ai-guardrails test

p2-proof: ## Portfolio 2: deny tests in a sandbox account (see SANDBOX-PROOF.md)
	terraform/modules/ai-guardrails/tests/deny-tests.sh

p2-down: ## Portfolio 2: remove sandbox policies (run from the sandbox root that applied them)
	@echo "Destroy from the Terraform root that attached the module to the sandbox OU (SANDBOX-PROOF.md)."

p3-up: ## Portfolio 3: kind cluster, then every troubleshooting and networking scenario end to end
	labs/lab-up.sh
	scripts/run-scenario.sh --all cka/troubleshooting cka/networking

p3-down: ## Portfolio 3: delete the kind cluster
	labs/lab-down.sh

p4-test: ## Portfolio 4: unit tests for the Python and Go tools
	python3 -m unittest discover -s tools/tests -t .
	python3 -m unittest discover -s tools/python/tests -t .
	cd tools/go/gpu-quota-controller/quota && go test ./...
	@if ls tools/go/kgpu/*_test.go >/dev/null 2>&1; then cd tools/go/kgpu && go test ./...; fi

site: ## Browse the course in a web page at http://127.0.0.1:8000/site/
	python3 tools/site/build_index.py
	python3 -m http.server 8000 --bind 127.0.0.1

.PHONY: help bootstrap test ui ui-test lab-up lab-down lab-rebuild cks-up kubeadm-up kubeadm-down drill next report ads tf-check p1-up p1-demo p1-down p1-eks-up p1-eks-down p2-test p2-proof p2-down p3-up p3-down p4-test site
