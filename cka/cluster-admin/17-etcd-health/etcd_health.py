#!/usr/bin/env python3
"""
ETCD Health Checker

Diagnoses etcd cluster issues:
- Member health
- Quorum status
- Leader election
- Alarms (NOSPACE, CORRUPT)
- Backup/restore guidance

Sources (snippets, not opened):
- etcd stores all Kubernetes cluster state
- Quorum: (n/2)+1 members needed
- NOSPACE alarm blocks writes until cleared
- Backup: etcdctl snapshot save

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


def parse_health_output(output: str) -> dict[str, Any]:
    """Parse etcdctl endpoint health output."""
    try:
        data = json.loads(output)
        return {
            "healthy": data.get("health") == "true",
            "reason": data.get("reason", ""),
        }
    except (json.JSONDecodeError, TypeError):
        return {"healthy": False, "reason": "Invalid output"}


def parse_member_list(output: str) -> list[dict[str, Any]]:
    """Parse etcdctl member list output."""
    members = []
    lines = output.strip().split("\n")

    for line in lines:
        # Skip header and separator lines
        if line.startswith("+") or line.startswith("|") and "ID" in line:
            continue
        if not line.strip() or "|" not in line:
            continue

        parts = [p.strip() for p in line.split("|") if p.strip()]
        if len(parts) >= 5:
            members.append({
                "id": parts[0],
                "status": parts[1],
                "name": parts[2],
                "peer_addrs": parts[3],
                "client_addrs": parts[4],
            })

    return members


def quorum_needed(total: int) -> int:
    """Calculate quorum needed for n members."""
    return (total // 2) + 1


def has_quorum(total: int, healthy: int) -> bool:
    """Check if cluster has quorum."""
    return healthy >= quorum_needed(total)


def parse_alarms(output: str) -> list[str]:
    """Parse etcdctl alarm list output."""
    alarms = []
    for line in output.split("\n"):
        if "alarm:" in line.lower():
            match = re.search(r"alarm:(\w+)", line, re.IGNORECASE)
            if match and match.group(1).upper() != "NONE":
                alarms.append(match.group(1).upper())
    return alarms


def diagnose_cluster(status: dict[str, Any]) -> dict[str, Any]:
    """Diagnose etcd cluster status."""
    members = status.get("members", [])
    alarms = status.get("alarms", [])
    leader = status.get("leader")

    total = len(members)
    healthy_count = sum(1 for m in members if m.get("healthy", False))

    # Check alarms first (most critical)
    if alarms:
        return {
            "issue": "alarm_active",
            "detail": f"Active alarms: {', '.join(alarms)}",
            "alarms": alarms,
        }

    # Check quorum
    if total > 0 and not has_quorum(total, healthy_count):
        return {
            "issue": "lost_quorum",
            "detail": f"Only {healthy_count}/{total} members healthy, need {quorum_needed(total)}",
            "total": total,
            "healthy": healthy_count,
        }

    # Check leader
    if not leader and total > 0:
        return {
            "issue": "no_leader",
            "detail": "No leader elected - cluster cannot process writes",
        }

    # All good
    return {
        "issue": "none",
        "detail": f"Cluster healthy: {healthy_count}/{total} members, leader: {leader}",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")
    alarms = diagnosis.get("alarms", [])

    if issue == "no_leader":
        recs.extend([
            "No leader elected - cluster cannot process writes",
            "Check network connectivity between etcd members",
            "Check etcd logs: journalctl -u etcd -n 100",
            "Verify all members can reach each other on port 2380",
            "May need to remove and re-add unhealthy members",
        ])

    elif issue == "lost_quorum":
        recs.extend([
            "CRITICAL: Cluster cannot elect leader without quorum",
            "If majority of members are permanently lost, restore from backup",
            "etcdctl snapshot restore <backup> --data-dir=/var/lib/etcd-new",
            "Consider reducing cluster to single node temporarily",
        ])

    elif issue == "alarm_active":
        if "NOSPACE" in alarms:
            recs.extend([
                "Cluster is out of space - writes are blocked",
                "1. Compact: etcdctl compact $(etcdctl endpoint status --write-out=json | jq '.[] | .Status.header.revision')",
                "2. Defragment: etcdctl defrag",
                "3. Disarm: etcdctl alarm disarm",
                "Consider increasing --quota-backend-bytes",
            ])
        if "CORRUPT" in alarms:
            recs.extend([
                "Data corruption detected - restore from backup immediately",
                "etcdctl snapshot restore <backup>",
                "Do not attempt to repair corrupted data",
            ])

    else:
        recs.extend([
            "Cluster is healthy",
            "Regular backup: etcdctl snapshot save /backup/etcd-$(date +%Y%m%d).db",
            "Monitor: etcdctl endpoint health --cluster",
        ])

    return recs


def validate_snapshot_path(path: str) -> dict[str, Any]:
    """Validate a snapshot file path."""
    p = Path(path)

    if not p.exists():
        return {"valid": False, "error": "File does not exist"}

    if p.suffix not in [".db", ".snap"]:
        return {"valid": False, "error": "Expected .db or .snap extension"}

    size = p.stat().st_size
    if size < 1024:
        return {"valid": False, "error": f"File too small ({size} bytes)"}

    return {"valid": True, "size_mb": size / (1024 * 1024)}


def get_backup_command(path: str, endpoint: str = "https://127.0.0.1:2379") -> str:
    """Generate etcdctl backup command."""
    return f"""ETCDCTL_API=3 etcdctl \\
  --endpoints={endpoint} \\
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \\
  --cert=/etc/kubernetes/pki/etcd/server.crt \\
  --key=/etc/kubernetes/pki/etcd/server.key \\
  snapshot save {path}"""


def get_restore_command(snapshot: str, data_dir: str = "/var/lib/etcd-restore") -> str:
    """Generate etcdctl restore command."""
    return f"""ETCDCTL_API=3 etcdctl snapshot restore {snapshot} \\
  --data-dir={data_dir}

# Then update etcd manifest to use new data-dir:
# sed -i 's|/var/lib/etcd|{data_dir}|g' /etc/kubernetes/manifests/etcd.yaml"""


def main():
    """Run etcd health check from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Check etcd health")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--backup-cmd", metavar="PATH", help="Show backup command")
    parser.add_argument("--restore-cmd", metavar="SNAPSHOT", help="Show restore command")
    args = parser.parse_args()

    if args.backup_cmd:
        print(get_backup_command(args.backup_cmd))
        sys.exit(0)

    if args.restore_cmd:
        print(get_restore_command(args.restore_cmd))
        sys.exit(0)

    # Demo with sample data
    sample_status = {
        "members": [
            {"name": "etcd0", "status": "started", "healthy": True},
            {"name": "etcd1", "status": "started", "healthy": True},
            {"name": "etcd2", "status": "started", "healthy": True},
        ],
        "alarms": [],
        "leader": "etcd0",
    }

    diagnosis = diagnose_cluster(sample_status)
    diagnosis["recommendations"] = get_recommendations(diagnosis)

    if args.json:
        print(json.dumps(diagnosis, indent=2))
    else:
        print(f"Issue: {diagnosis['issue']}")
        print(f"Detail: {diagnosis.get('detail', 'N/A')}")
        print("Recommendations:")
        for rec in diagnosis["recommendations"]:
            print(f"  - {rec}")

    sys.exit(0)


if __name__ == "__main__":
    main()
