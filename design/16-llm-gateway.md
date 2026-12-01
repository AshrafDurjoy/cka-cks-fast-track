# Design 16: an LLM gateway with routing and guardrails

Status: not run. 40-minute spoken design. Bank and AI company ads in `docs/employers.md` name an AI gateway, inference routing and guardrails; numbers are invented assumptions.

## Requirements

- One internal endpoint for 100 apps to call hosted models (Bedrock, vendor APIs) and self-hosted ones (design 01).
- Route by model, cost and region; enforce per-team budgets; block restricted data; log every call for audit.
- Out of scope: training models.

## Numbers

| Item | Working |
| --- | --- |
| Traffic | 500 requests per second at peak |
| Tokens | 1,500 per request, so 750,000 tokens per second |
| Gateway overhead budget | under 50 ms p95, small next to model latency |
| Audit volume | 500/s x 4 KB metadata = 2 MB/s (prompts stored only where policy allows) |

## Design

- Stateless gateway on Kubernetes (OpenAI-compatible API) behind internal load balancing; app identity by workload token, no shared keys.
- Policy step before the call: data classification check (PII detection, allowed model per data class), prompt-injection filters, size limits.
- Router: model alias to provider and region, fallbacks when a provider errors or is slow, cheapest model that meets the app's tier.
- Budgets: token counts per team in a fast store, hard and soft limits (rate limiter from design 07).
- After the call: output filters, token accounting, audit event (design 11), metrics (latency, errors, cost per team).
- Caching of identical requests where safe.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Provider outage | Apps fail | Fallback routes, circuit breakers |
| Guardrail false positives | Blocked work | Tuned per data class, appeal path, measured block rate |
| Gateway becomes a bottleneck | Everyone slow | Horizontal scaling, streaming responses, no heavy work in line |
| Data leak to a non-approved model | Compliance breach | Deny by default per data class, tested policies |

## Trade-offs

Central gateway (control, audit, single point of failure) versus SDK in every app (no hop, no control); strict guardrails (safe, friction) versus light ones; build versus an open-source gateway (LiteLLM, Envoy AI Gateway, not checked).

## Spoken-review checklist

- [ ] Overhead budget for the gateway
- [ ] Policy before and after the call
- [ ] Routing and fallbacks
- [ ] Cost per team and audit

## Free on the M1

A small gateway in kind in front of llama.cpp (`ai-infra/llamacpp`), with a toy PII filter.

## Sources

- `docs/employers.md` (read this cycle). LiteLLM and Envoy AI Gateway docs, OWASP Top 10 for LLM applications: not opened this cycle, not checked.
