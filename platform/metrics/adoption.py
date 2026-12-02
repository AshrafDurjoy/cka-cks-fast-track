"""Golden-path adoption from Backstage catalog entities (the B52 template tags its components
"golden-path"). The leading number to report while DORA deltas take months to show. Status: unit tested.

  python3 platform/metrics/adoption.py catalog.json
"""

import json
import sys


def _on_path(e):
    return "golden-path" in e.get("metadata", {}).get("tags", [])


def share(entities):
    comps = [e for e in entities if e.get("kind", "Component") == "Component"]
    return sum(1 for e in comps if _on_path(e)) / len(comps) if comps else 0.0


def by_team(entities):
    teams = {}
    for e in entities:
        owner = e.get("spec", {}).get("owner", "unknown")
        teams.setdefault(owner, []).append(_on_path(e))
    return {t: sum(v) / len(v) for t, v in sorted(teams.items())}


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        ents = json.load(f)
    print(json.dumps({"share": round(share(ents), 3), "by_team": by_team(ents)}))
