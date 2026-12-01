"""Check a training job's placement before it burns GPU hours: all ranks in one rack (when asked) and
every node's NIC at spec speed. Status: unit tested against fake-nodes.json.

Real input: `kubectl get pods -o json` for rank to node, and node labels (rack, block) plus the NIC speed
from a node exporter or `ethtool`. Label names in a real fleet are site specific.

  python3 gpu/networking/topology_check.py placement.json fake-nodes.json --nic-gbps 400 --same-rack
"""

import argparse
import json


def check(placement, nodes, nic_gbps, same_rack=False):
    issues = []
    racks = set()
    for node in sorted(set(placement.values())):
        info = nodes.get(node)
        if info is None:
            issues.append(f"{node}: not in node list")
            continue
        racks.add(info["rack"])
        if info["nic_gbps"] < nic_gbps:
            issues.append(f"{node}: NIC {info['nic_gbps']} Gb/s below spec {nic_gbps} Gb/s "
                          "(link trained down? check ethtool and cables)")
    if same_rack and len(racks) > 1:
        issues.append(f"job spans {len(racks)} racks ({', '.join(sorted(racks))}): cross-rack all-reduce is slower")
    return issues


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("placement")
    ap.add_argument("nodes")
    ap.add_argument("--nic-gbps", type=int, default=400)
    ap.add_argument("--same-rack", action="store_true")
    a = ap.parse_args()
    with open(a.placement) as f, open(a.nodes) as g:
        found = check(json.load(f), json.load(g), a.nic_gbps, a.same_rack)
    print("\n".join(found) or "OK")
    raise SystemExit(1 if found else 0)
