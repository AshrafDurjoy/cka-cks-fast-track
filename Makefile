# One entry point per step. Status: not run unless noted in docs/tracker.md.
SHELL := /usr/bin/env bash
.DEFAULT_GOAL := help

help: ## List targets
	@grep -E '^[a-z0-9-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-22s %s\n", $$1, $$2}'

bootstrap: ## Install tools from Brewfile (new laptop)
	brew bundle --file=Brewfile

test: ## Offline tests: unit tests, bats structure tests, shellcheck
	python3 -m unittest discover -s tools/tests -t .
	bats labs/tests/lab.bats tests/scenarios.bats
	@if [ -d labs/kubeadm/tests ]; then bats labs/kubeadm/tests; fi
	@if [ -d cks/_lab/tests ]; then bats cks/_lab/tests; fi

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

.PHONY: help bootstrap test lab-up lab-down lab-rebuild cks-up kubeadm-up kubeadm-down drill next report ads tf-check
