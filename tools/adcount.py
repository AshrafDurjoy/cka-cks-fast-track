"""Step 0: count skills in real job ads you have opened and saved.

Save each ad you open as market/ads/NN.md with front matter:

  ---
  category: enterprise-ai | ai-platform | frontier
  title: Senior Platform Engineer
  company: <name>
  url: <link>
  opened: YYYY-MM-DD
  ---
  <paste the ad text>

market/ads/ is git-ignored so ad text never enters the repo. Only counts do.

Usage: python3 tools/adcount.py market/ads > market/counts.md
"""

import glob
import os
import re
import sys

CATEGORIES = ["enterprise-ai", "ai-platform", "frontier"]

# Skill -> regex patterns. Case-insensitive unless the pattern starts with (?-i).
SKILLS = {
    "Kubernetes": [r"kubernetes", r"\bk8s\b", r"\beks\b", r"\baks\b", r"\bgke\b", r"openshift"],
    "CKA/CKS": [r"\bcka\b", r"\bcks\b", r"certified kubernetes"],
    "Terraform": [r"terraform", r"opentofu", r"terragrunt"],
    "AWS": [r"\baws\b", r"amazon web services"],
    "Azure": [r"\bazure\b"],
    "GCP": [r"\bgcp\b", r"google cloud"],
    "GitOps": [r"gitops", r"argo ?cd", r"\bflux\b"],
    "CI/CD": [r"ci/cd", r"github actions", r"gitlab ci", r"jenkins"],
    "Observability": [r"prometheus", r"grafana", r"opentelemetry", r"observability", r"datadog"],
    "Python": [r"python"],
    "Go": [r"(?-i:\bGo\b)", r"golang"],
    "Landing zone": [r"landing zones?", r"control tower", r"account vending", r"multi-account"],
    "Guardrails/policy": [r"\bscps?\b", r"service control polic", r"guardrails?", r"policy as code", r"\bopa\b", r"kyverno"],
    "Security/compliance": [r"devsecops", r"compliance", r"regulat", r"\biso ?27001\b", r"\bsoc ?2\b"],
    "Networking": [r"transit gateway", r"\bvpc\b", r"\bdns\b", r"networking"],
    "Cost/FinOps": [r"finops", r"cost optimi[sz]", r"chargeback", r"\bbudgets?\b"],
    "GPU": [r"\bgpus?\b", r"\bcuda\b", r"nvidia"],
    "Model serving": [r"vllm", r"kserve", r"triton", r"model serving", r"inference", r"\bray\b"],
    "AI services": [r"bedrock", r"sagemaker", r"azure openai", r"vertex ai", r"generative ai", r"\bgenai\b", r"\bllms?\b", r"\bai\b"],
    "MLOps": [r"mlops", r"mlflow", r"kubeflow"],
}

AI_SKILLS = {"AI services", "Model serving", "GPU", "MLOps"}


def parse_ad(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError("ad is missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    if meta.get("category") not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}, got {meta.get('category')!r}")
    return meta, m.group(2)


def detect_skills(body: str) -> set[str]:
    found = set()
    for skill, patterns in SKILLS.items():
        for pat in patterns:
            flags = 0 if pat.startswith("(?-i") else re.I
            if re.search(pat, body, flags):
                found.add(skill)
                break
    return found


def tally(ads: list[tuple[dict, str]]) -> dict[str, dict[str, int]]:
    table = {s: {c: 0 for c in CATEGORIES} | {"total": 0} for s in SKILLS}
    for meta, body in ads:
        for s in detect_skills(body):
            table[s][meta["category"]] += 1
            table[s]["total"] += 1
    return {s: {k: v for k, v in row.items() if v or k == "total"} for s, row in table.items()}


def landing_zone_plus_ai(ads: list[tuple[dict, str]]) -> int:
    n = 0
    for _, body in ads:
        skills = detect_skills(body)
        if ("Landing zone" in skills or "Guardrails/policy" in skills) and skills & AI_SKILLS:
            n += 1
    return n


def render(ads: list[tuple[dict, str]]) -> str:
    counts = {c: sum(1 for m, _ in ads if m["category"] == c) for c in CATEGORIES}
    table = tally(ads)
    lines = [
        f"Ads counted: {len(ads)} ("
        + ", ".join(f"{c}: {n}" for c, n in counts.items())
        + ")",
        "",
        "| Skill | " + " | ".join(CATEGORIES) + " | Total |",
        "| --- | " + " | ".join("---" for _ in CATEGORIES) + " | --- |",
    ]
    for skill, row in sorted(table.items(), key=lambda kv: -kv[1]["total"]):
        cells = " | ".join(str(row.get(c, 0)) for c in CATEGORIES)
        lines.append(f"| {skill} | {cells} | {row['total']} |")
    lines += ["", f"Ads asking for landing zone or guardrails AND AI: {landing_zone_plus_ai(ads)} of {len(ads)}"]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    folder = argv[0] if argv else "market/ads"
    ads = []
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        with open(path, encoding="utf-8") as f:
            ads.append(parse_ad(f.read()))
    if not ads:
        print(f"no ads found in {folder}", file=sys.stderr)
        return 1
    print(render(ads))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
