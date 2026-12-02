# Platform MCP server with controls

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes (Python stdlib, kind). Namespace: `mcp` for the identity, `payments` as the namespace it may read.

## Why

AI labs and banks want agents that can look at production without being able to break it. MCP (Model Context Protocol) is how agents call tools. Interviewers ask how you would make that safe: this lab is the answer you can show.

## Steps

1. **Read the core.** `mcp_server.py`: `TOOLS` is the registry, `ROLES` the allow-list, `PINS` the SHA-256 of each tool spec. Run `python3 tests/test_server.py` and read each control test.
2. **Try poisoning.** Add a sentence to a tool description and start Python with `import mcp_server; mcp_server.Server({}, "x", print)`: it raises PinMismatch. Undo the edit.
3. **Run over HTTP.** `tests/integration.sh`, then by hand: `MCP_TOKENS_FILE=tokens.json python3 http_server.py --fake` and curl `initialize`, `tools/list` and `tools/call`.
4. **Lock the identity down.** Apply `deploy/rbac.yaml` and run `tests/functional.sh`: list pods yes; delete, exec, secrets and kube-system no.
5. **Point an agent at it.** `tests/e2e.sh` runs the stdio server as the ServiceAccount and finds a crashlooping pod. To wire a real agent, register `python3 stdio.py --context mcp-sa` as a stdio MCP server in its config.
6. **Explain the governance.** Read `governance.md` and do acceptance item 4 out loud.

## Cloud Foundation tie-back

Guardrails twice, as in a landing zone: the allow-list is the IAM policy, RBAC is the SCP that holds even when the first layer is wrong, and the audit records go to a central log like CloudTrail to the log archive account.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- MCP JSON-RPC method names (initialize, tools/list, tools/call) and the protocol version string: from memory, not checked against the specification.
- Regulatory points: see `governance.md` (snippets, not opened).
- Earlier MCP security sweep (cycle 17) for token issuer validation and tool poisoning: snippets, not opened.
