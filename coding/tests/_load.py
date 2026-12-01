"""Loads a coding module, either the worked solutions or your blank practice copy. Status: not run."""

import importlib
import os


def load(name):
    pkg = "coding.practice" if os.environ.get("CODING_PRACTICE") else "coding"
    return importlib.import_module(f"{pkg}.{name}")
