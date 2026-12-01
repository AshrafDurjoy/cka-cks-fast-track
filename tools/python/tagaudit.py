"""Tag audit for AWS resources, from the Resource Groups Tagging API JSON.

Usage (Status: not run):
  aws resourcegroupstaggingapi get-resources --profile sandbox --output json \
    | python3 -m tools.python.tagaudit --require CostCentre Owner

Exit code 1 if any resource is missing a required tag, so CI can fail on it. Plan day 17.
"""

import argparse
import json
import sys


def missing_tags(data, required):
    out = {}
    for r in data.get("ResourceTagMappingList", []):
        have = {t["Key"] for t in r.get("Tags", []) if t.get("Value")}
        gaps = [k for k in required if k not in have]
        if gaps:
            out[r["ResourceARN"]] = gaps
    return out


def exit_code(report):
    return 1 if report else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Report resources missing required tags")
    ap.add_argument("--require", nargs="+", required=True)
    args = ap.parse_args(argv)
    report = missing_tags(json.load(sys.stdin), args.require)
    for arn, gaps in sorted(report.items()):
        print(f"{arn}\tmissing: {', '.join(gaps)}")
    return exit_code(report)


if __name__ == "__main__":
    sys.exit(main())
