#!/usr/bin/env python3
"""Check an RFP summary (.md) and response plan (.csv) against the skill's rules.

Usage: python3 validate_outputs.py <summary.md> <plan.csv>

Exit 0 if both pass. Exit 1 and list every problem if not.
This checks structure only. It cannot check that facts match the RFP.
Python 3 standard library only.
"""

import csv
import re
import sys
from pathlib import Path

HEADER = ["id", "category", "item", "details", "source", "priority"]
CATEGORIES = [
    "Document Overview",
    "Key Sections",
    "Content Sources",
    "Formatting Guidelines",
    "Key Points to Address",
    "Quality Checklist",
]
PRIORITIES = {"High", "Medium", "Low"}
PREAMBLE = re.compile(
    r"^\s*(here is|here's|here are|of course|sure|certainly|absolutely|below is|i have|i've)\b",
    re.IGNORECASE,
)


def check_summary(path: Path) -> list[str]:
    problems = []
    if not path.is_file():
        return [f"summary: file not found: {path}"]
    text = path.read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        return ["summary: file is empty"]

    first = lines[0]
    if first.lstrip().startswith("```"):
        problems.append("summary: is wrapped in a code fence; output only the Markdown")
    if PREAMBLE.match(first):
        problems.append(f"summary: starts with conversational text: {first.strip()[:60]!r}")

    h2 = [line.strip() for line in text.splitlines() if re.match(r"^##\s+\S", line)]
    if len(h2) < 3:
        problems.append(f"summary: needs clear ## sections (found {len(h2)}, want at least 3)")
    if not h2 or not re.match(r"^##\s+Key Takeaways\s*$", h2[-1], re.IGNORECASE):
        problems.append("summary: last ## heading must be 'Key Takeaways'")

    if not re.search(r"^\s*[-*]\s+\S", text, re.MULTILINE):
        problems.append("summary: no bullet points found")
    if "**" not in text:
        problems.append("summary: no **bold** emphasis found")

    # Overview: the first non-heading paragraph should be 2-3 sentences (allow 1-4 for tolerance).
    paragraph = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            if paragraph:
                break
            continue
        if not stripped:
            if paragraph:
                break
            continue
        if re.match(r"^([-*]|\d+\.)\s", stripped) or stripped.startswith("|"):
            break
        paragraph.append(stripped)
    if not paragraph:
        problems.append("summary: must start with a short overview paragraph before the sections")
    else:
        overview = " ".join(paragraph)
        sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z*\"(])", overview) if s.strip()]
        if not 1 <= len(sentences) <= 4:
            problems.append(f"summary: overview should be 2-3 sentences (found about {len(sentences)})")

    tail = text.rstrip().splitlines()[-1].strip() if text.strip() else ""
    if PREAMBLE.match(tail) or re.match(r"^(let me know|i hope|feel free)\b", tail, re.IGNORECASE):
        problems.append(f"summary: ends with conversational text: {tail[:60]!r}")
    return problems


def check_plan(path: Path) -> list[str]:
    problems = []
    if not path.is_file():
        return [f"plan: file not found: {path}"]
    raw = path.read_text(encoding="utf-8-sig")
    if raw.lstrip().startswith("```"):
        problems.append("plan: is wrapped in a code fence; output only CSV")
        return problems

    try:
        rows = list(csv.reader(raw.splitlines(), strict=True))
    except csv.Error as exc:
        return [f"plan: not valid CSV: {exc}"]
    rows_with_line = [(i + 1, r) for i, r in enumerate(rows)]
    blank = [n for n, r in rows_with_line if not r or all(not c.strip() for c in r)]
    if blank:
        problems.append(f"plan: blank lines at {blank[:5]}")
    rows_with_line = [(n, r) for n, r in rows_with_line if r and any(c.strip() for c in r)]
    if not rows_with_line:
        return problems + ["plan: file is empty"]

    _, header = rows_with_line[0]
    if [h.strip() for h in header] != HEADER:
        problems.append(f"plan: header must be {','.join(HEADER)} (found {','.join(header)})")
    data = rows_with_line[1:]
    if not data:
        problems.append("plan: has no data rows")

    seen = []
    for line_no, row in data:
        if len(row) != len(HEADER):
            problems.append(f"plan: line {line_no} has {len(row)} fields, want {len(HEADER)}")
            continue
        rid, category, item, details, _source, priority = (c.strip() for c in row)
        if not rid.isdigit():
            problems.append(f"plan: line {line_no} id {rid!r} is not a number")
        if category not in CATEGORIES:
            problems.append(f"plan: line {line_no} category {category!r} is not one of the six allowed values")
        else:
            seen.append(category)
        if not item:
            problems.append(f"plan: line {line_no} has an empty item")
        if not details:
            problems.append(f"plan: line {line_no} has empty details")
        if priority not in PRIORITIES:
            problems.append(f"plan: line {line_no} priority {priority!r} must be High, Medium or Low")

    missing = [c for c in CATEGORIES if c not in seen]
    if missing:
        problems.append(f"plan: missing categories: {', '.join(missing)}")

    ids = [r[0].strip() for _, r in data if len(r) == len(HEADER)]
    if ids and ids != [str(i) for i in range(1, len(ids) + 1)]:
        problems.append("plan: ids should run 1, 2, 3, ... in order")

    order = [CATEGORIES.index(c) for c in seen]
    if order != sorted(order):
        problems.append("plan: rows should be grouped by category in the standard order")
    return problems


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python3 validate_outputs.py <summary.md> <plan.csv>", file=sys.stderr)
        sys.exit(1)
    problems = check_summary(Path(sys.argv[1])) + check_plan(Path(sys.argv[2]))
    if problems:
        print("FAIL")
        for p in problems:
            print(f"- {p}")
        sys.exit(1)
    print("PASS: summary and plan meet the structure rules.")


if __name__ == "__main__":
    main()
