# Governing an MCP server in a bank

Status: not run. A 10-minute talk track for interviews, built on `ai-infra/mcp/`. Regulatory points are from sweep snippets (cycle 31), not opened; check before quoting.

## What the regulators lean on (not checked)

- No AI-specific UK rulebook yet: the FCA uses the Consumer Duty and the Senior Managers and Certification Regime (a named person owns each system), the PRA uses model risk management, the ICO covers automated decisions.
- Bank of England 2026 survey: 80% of firms with agents in production use them for decision support (the agent recommends, a human decides and acts).
- PRA, FCA and Bank joint note (November 2026) on cyber risk and resilience for AI.

## Controls this repo implements, and the policy behind each

| Control | Where | Policy it answers |
| --- | --- | --- |
| Tool registry: only listed tools exist | `TOOLS` in `mcp_server.py` | Inventory of AI systems and their capabilities |
| Description pinned by SHA-256, server refuses to start on change | `PINS`, `verify_pins` | Change control: a tool change is a reviewed change (tool poisoning) |
| Role allow-list per tool, issuer check | `ROLES`, `handle` | Least privilege, named access |
| Read-only by design and by RBAC | tools, `deploy/rbac.yaml` | Decision support only, no autonomous action |
| Strict argument schema | `_call` | Input validation at the trust boundary |
| Results marked untrusted, output cap | `_meta.untrusted`, `max_bytes` | Prompt injection from data is contained by the agent's policy |
| Audit record per call (who, tool, args, outcome) | `audit` callback | Evidence for the accountable owner |
| Per-caller rate limit | `Bucket` | Runaway agents and cost |

## Process (what you would add at a bank)

1. **Register**: each MCP server has an owner (SM&CR), a risk rating and a data classification.
2. **Review pin changes**: a PR that changes `PINS` needs a second approver from the platform risk group.
3. **Approval for any write tool**: write tools return a proposed change; a human approves in the ticket system; the server executes only an approved change ID.
4. **Monitor**: audit records to the SIEM; alert on forbidden or rate-limited spikes per caller.
5. **Test**: prompt-injection cases (like the "ignore previous instructions" event in the unit tests) run in CI.

## Cloud Foundation tie-back

Same shape as account vending controls: a registry (accounts), guardrails enforced twice (SCPs and IAM, here RBAC and the allow-list), and an audit trail to a central log account.

## Sources

- FCA agentic AI pages, Bank of England "Artificial intelligence in UK financial services - 2026", PRA/FCA/Bank AI cyber effective practices (November 2026), NeuralTrust UK AI governance blog: search snippets in sweep cycle 31, not opened.
