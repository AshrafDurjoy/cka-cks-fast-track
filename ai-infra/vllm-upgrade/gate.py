"""Canary gate for a serving engine upgrade: compare the new version with the old at each traffic step
and promote, hold or roll back. Status: unit tested.

Default rules: p95 latency no more than 10% worse, eval score no more than 1 point lower, error rate
under 1%, and at least 200 requests at the step before judging.
"""

STEPS = (5, 25, 50, 100)
RULES = {"max_latency_ratio": 1.10, "max_score_drop": 1.0, "max_error_rate": 0.01, "min_requests": 200}


def judge(old, new, rules=RULES):
    reasons = []
    if new["requests"] < rules["min_requests"]:
        return {"verdict": "hold", "reasons": [f"only {new['requests']} requests, need {rules['min_requests']}"]}
    if new["p95_ms"] > old["p95_ms"] * rules["max_latency_ratio"]:
        reasons.append(f"p95 {new['p95_ms']} ms vs {old['p95_ms']} ms (over {rules['max_latency_ratio']:.0%})")
    if old["eval_score"] - new["eval_score"] > rules["max_score_drop"]:
        reasons.append(f"eval score {new['eval_score']} vs {old['eval_score']}")
    if new["error_rate"] > rules["max_error_rate"]:
        reasons.append(f"error rate {new['error_rate']:.2%}")
    return {"verdict": "rollback" if reasons else "promote", "reasons": reasons or ["within all limits"]}


def rollout(old, results_by_step, rules=RULES):
    """results_by_step: {percent: new_metrics}. Walk the steps; stop at the first hold or rollback."""
    log = []
    for step in STEPS:
        new = results_by_step.get(step)
        if new is None:
            log.append((step, "hold", ["no data yet"]))
            return {"final": "hold", "at": step, "log": log}
        j = judge(old, new, rules)
        log.append((step, j["verdict"], j["reasons"]))
        if j["verdict"] != "promote":
            return {"final": j["verdict"], "at": step, "log": log}
    return {"final": "promoted", "at": 100, "log": log}
