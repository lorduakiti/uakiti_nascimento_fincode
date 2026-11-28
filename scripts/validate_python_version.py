#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Here’s a small Python script that validates the running interpreter’s version.
# It supports exact, minimum, and maximum constraints and exits with a non‑zero code if the constraint isn’t met.

# Examples:
# - Check minimum version 3.8: python validate_python_version.py --min 3.8
# - Check exact version 3.11.6: python validate_python_version.py --exact 3.11.6
# - Check range 3.9 to 3.12 inclusive: python validate_python_version.py --min 3.9 --max 3.12
# - Print the current version only: python validate_python_version.py
#
# If you just want a tiny inline check in another script:
#
# import sys
# REQUIRED = (3, 8)
# if sys.version_info < REQUIRED:
#     raise SystemExit("Python {}.{}+ required, found {}".format(REQUIRED[0], REQUIRED[1], sys.version.split()[0]))

import argparse
import sys


def parse_version(text):
    """Parse a 'major[.minor[.micro]]' version string into a 3-int tuple."""
    parts = text.strip().split(".")
    if not (1 <= len(parts) <= 3):
        raise argparse.ArgumentTypeError("Invalid version '{}'".format(text))
    nums = []
    for p in parts:
        if not p or not all("0" <= ch <= "9" for ch in p):
            raise argparse.ArgumentTypeError("Invalid version '{}'".format(text))
        nums.append(int(p))
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums)


def version_str(v):
    """Format a 3-int version tuple as 'major.minor.micro'."""
    return "{}.{}.{}".format(v[0], v[1], v[2])


def main():
    """Validate the running Python version against CLI constraints."""
    parser = argparse.ArgumentParser(description="Validate the current Python version.")
    parser.add_argument("--exact", type=parse_version, help="Exact required version, e.g. 3.11.6")
    parser.add_argument("--min", dest="min_v", type=parse_version, help="Minimum version (inclusive), e.g. 3.8")
    parser.add_argument("--max", dest="max_v", type=parse_version, help="Maximum version (inclusive), e.g. 3.12")
    args = parser.parse_args()

    if args.exact is not None and (args.min_v is not None or args.max_v is not None):
        sys.stderr.write("Cannot combine --exact with --min/--max\n")
        return 2

    if args.min_v is not None and args.max_v is not None and args.min_v > args.max_v:
        sys.stderr.write(
            "Invalid range: --min ({}) cannot be greater than --max ({})\n".format(
                version_str(args.min_v), version_str(args.max_v)
            )
        )
        return 2

    current = (sys.version_info[0], sys.version_info[1], sys.version_info[2])

    # If no constraints provided, just print the version and exit 0
    if args.exact is None and args.min_v is None and args.max_v is None:
        print(version_str(current))
        return 0

    ok = True
    req_desc = []

    if args.exact is not None:
        req_desc.append("exactly {}".format(version_str(args.exact)))
        if current != args.exact:
            ok = False

    if args.min_v is not None:
        req_desc.append(">= {}".format(version_str(args.min_v)))
        if current < args.min_v:
            ok = False

    if args.max_v is not None:
        req_desc.append("<= {}".format(version_str(args.max_v)))
        if current > args.max_v:
            ok = False

    if ok:
        print("OK: Python {} satisfies {}".format(version_str(current), " and ".join(req_desc)))
        return 0
    else:
        sys.stderr.write("FAIL: Python {} does not satisfy {}\n".format(version_str(current), " and ".join(req_desc)))
        return 1


if __name__ == "__main__":
    sys.exit(main())
