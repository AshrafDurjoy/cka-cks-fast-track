# Acceptance and test map: B67 serving stack decision guide

Status: unit, integration, functional, end to end and performance run on the build laptop (the chooser needs no cluster); acceptance is for Ashraf.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Engine and stack rules, team warning, hardware guard (8) | `python3 -m unittest tools.python.tests.test_stack_choice` | Build laptop | Pass |
| Integration | CLI on the four worked cases in design 23 | `tools/python/tests/b67_integration.sh` | Build laptop | Pass |
| Functional | Each case returns the documented engine, stack and extras | same script | Build laptop | Pass |
| End to end | Design doc cases and chooser agree; the labs each case points to exist | same script plus `ls ai-infra/llm-gateway ai-infra/kserve ai-infra/llm-d ai-infra/lws` | Build laptop | Pass |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 decisions under 1 s | `test_stack_choice.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | an agent product with 80% shared system prompt on 8 replicas | you choose | SGLang on llm-d, and you explain RadixAttention and cache-aware routing | `python3 -m tools.python.stack_choice --prefix-reuse 0.8 --replicas 8` |
| 2 | 30 small internal models used a few times an hour | you choose | KServe Serverless with scale to zero, and the cold-start trade-off | `--traffic bursty --scale-to-zero` |
| 3 | a 405B model on 16 GPUs per replica | you choose | LWS groups under the stack, spare groups (`ai-infra/lws/group_sim.py`) | `--gpus-per-replica 16` |
| 4 | an interviewer asks "vLLM, SGLang, KServe, llm-d or Dynamo?" | you answer in 5 minutes | the two choices, the signals for each, start simple, measure before splitting | `design/23-serving-stacks.md`, spoken |
