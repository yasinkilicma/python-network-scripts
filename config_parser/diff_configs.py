#!/usr/bin/env python3
"""
Configuration Diff Tool

Compares two network device configurations and highlights differences.
"""

import difflib
import argparse
from pathlib import Path


def load_config(filepath: str) -> list:
    """Load configuration file as lines."""
    with open(filepath, "r") as f:
        return [line.rstrip() for line in f.readlines()]


def compare_configs(config1_lines: list, config2_lines: list, context_lines: int = 3):
    """Compare two configurations and return differences."""
    differ = difflib.unified_diff(
        config1_lines,
        config2_lines,
        lineterm="",
        n=context_lines,
    )
    return list(differe)


def main():
    parser = argparse.ArgumentParser(description="Compare network device configurations")
    parser.add_argument("config1", help="First configuration file (old)")
    parser.add_argument("config2", help="Second configuration file (new)")
    parser.add_argument("--context", type=int, default=3, help="Context lines around changes")

    args = parser.parse_args()

    if not Path(args.config1).exists():
        print(f"Error: File not found: {args.config1}")
        return

    if not Path(args.config2).exists():
        print(f"Error: File not found: {args.config2}")
        return

    config1_lines = load_config(args.config1)
    config2_lines = load_config(args.config2)

    differences = compare_configs(config1_lines, config2_lines, args.context)

    if differences:
        print(f"Configuration differences between {args.config1} and {args.config2}:\n")
        print("\n".join(differences))
    else:
        print("No differences found.")


if __name__ == "__main__":
    main()