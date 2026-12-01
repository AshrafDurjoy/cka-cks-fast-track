# Project 4: Python and Go tools with tests

Status: not run here except the unit tests noted below.

## What it proves

You write the small, tested tools a platform team lives on, in the two languages the ads ask for most after Kubernetes (Python in 14 of 20, Go in 8 of 20, `GOAL.md`).

| Tool | Language | Does | Tests |
| --- | --- | --- | --- |
| `tools/python/podhealth.py` | Python | Pod health report per namespace | `tools/python/tests/test_podhealth.py` |
| `tools/python/tagaudit.py` | Python | Finds untagged cloud resources (cost ownership) | `test_small_tools.py` |
| `tools/python/bench.py` | Python | Load test for an OpenAI-compatible model server, p50 and p95 | `test_bench.py` |
| `tools/python/promq.py`, `alertsink.py`, `retry.py` | Python | Prometheus query, alert webhook sink, retry with backoff | `test_small_tools.py` |
| `tools/go/kgpu` | Go | Kubernetes CLI: GPU capacity and use per node | Go tests in the folder |
| `tools/go/gpu-quota-controller` | Go | Controller: GPU quota per team with scheduling gates | `quota/logic_test.go` (passes) |
| `tools/check-arm64.sh` | Bash | Checks images have arm64 builds | `tools/tests/check-arm64.bats` |

## Diagram

```
 kubectl / Prometheus / cloud APIs --> tool (pure logic + thin I/O) --> table or JSON
                                         |
                                   unit tests on the pure logic, fakes for the I/O
```

## Run it

| Command | Does | Free? |
| --- | --- | --- |
| `make p4-test` | Every unit test for these tools | Yes |
| `make p1-up` then `python3 -m tools.python.podhealth` | Tools against a live cluster | Yes |

## Numbers (fill from real runs)

| Measure | Value |
| --- | --- |
| Unit tests passing | |
| Lines of tool code vs test code | |
| One real use (what it found or saved) | |

## Failure write-up

Write about a bug a test caught before it shipped, or one that a test missed and what test you added after.
