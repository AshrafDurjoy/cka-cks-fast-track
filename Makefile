.PHONY: bootstrap lab-up lab-down verify scenarios selftest lint ai-up ai-down
bootstrap: ; bash scripts/bootstrap-mac.sh
lab-up: ; bash scripts/lab-up.sh
lab-down: ; bash scripts/lab-down.sh
verify: ; bash scripts/verify-lab.sh
scenarios: ; bash scripts/scenario.sh list
selftest: ; bash scripts/scenario.sh selftest
lint: ; shellcheck scripts/*.sh cka/troubleshooting/*/*.sh ai-infra/*/*.sh
ai-up: ; bash ai-infra/stage1-ollama/run.sh up
ai-down: ; bash ai-infra/stage1-ollama/run.sh down
