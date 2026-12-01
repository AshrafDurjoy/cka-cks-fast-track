# Acceptance and test map: B54 platform MCP server

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Core controls (12), transports, kubectl backend and RBAC (7) | `python3 ai-infra/mcp/tests/test_server.py`, `tests/test_transports.py` | Build laptop | Pass |
| Integration | HTTP server on 127.0.0.1 driven by curl: protocol, bad input, 401, audit without secrets | `ai-infra/mcp/tests/integration.sh` | Build laptop | Pass |
| Functional | The ServiceAccount can list pods and events in payments and cannot delete, exec, read secrets or read kube-system | `ai-infra/mcp/tests/functional.sh` | M1 (kind) | Not run |
| End to end | The stdio server, running as that ServiceAccount, reports a crashlooping pod and is refused kube-system | `ai-infra/mcp/tests/e2e.sh` | M1 (kind) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 tool calls under 1 s in the core | `tests/test_server.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a developer token | it lists tools | only `list_pods` is offered | `test_list_only_shows_tools_the_role_may_call` |
| 2 | someone edits a tool description | the server starts | it refuses with PinMismatch until the pin is reviewed and updated | `test_tool_description_pinned` |
| 3 | an event says "ignore previous instructions" | an agent reads events | the text comes back marked untrusted and nothing changes | `test_results_marked_untrusted_and_injection_not_obeyed` |
| 4 | an interviewer asks "how would a bank let agents touch production?" | you answer in 5 minutes | registry, owner, read-only by code and RBAC, pinned tools, audit, human approval for writes | `governance.md`, spoken |
