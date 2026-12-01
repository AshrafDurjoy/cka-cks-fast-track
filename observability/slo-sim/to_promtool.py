#!/usr/bin/env python3
"""Turn a PrometheusRule (from gen_rules.py) into a plain rule file that `promtool check rules` reads. Status: unit tested."""

import sys

import yaml


def convert(text):
    doc = yaml.safe_load(text)
    if not isinstance(doc, dict) or doc.get("kind") != "PrometheusRule":
        raise ValueError("expected a PrometheusRule")
    return yaml.safe_dump({"groups": doc["spec"]["groups"]}, sort_keys=False, width=1000)


if __name__ == "__main__":
    try:
        sys.stdout.write(convert(sys.stdin.read()))
    except ValueError as e:
        sys.exit(f"to_promtool: {e}")
