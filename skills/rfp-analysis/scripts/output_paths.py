#!/usr/bin/env python3
"""Print the summary and plan output paths for an RFP file, never reusing existing names.

Usage: python3 output_paths.py <rfp-file> [--out-dir <folder>]

Prints two lines:
  <out-dir>/<rfp-name>-summary.md
  <out-dir>/<rfp-name>-plan.csv

If either file already exists, both names get the same numeric suffix (-2, -3, ...)
so a summary and its plan always match. The output folder is created if needed.
"""

import argparse
import re
from pathlib import Path


def slug(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()
    return cleaned or "rfp"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("rfp_file")
    parser.add_argument("--out-dir", help="Folder for the outputs (default: the RFP's folder)")
    args = parser.parse_args()

    rfp = Path(args.rfp_file).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else rfp.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    base = slug(rfp.stem)
    n = 1
    while True:
        suffix = "" if n == 1 else f"-{n}"
        summary = out_dir / f"{base}-summary{suffix}.md"
        plan = out_dir / f"{base}-plan{suffix}.csv"
        if not summary.exists() and not plan.exists():
            break
        n += 1

    print(summary)
    print(plan)


if __name__ == "__main__":
    main()
