"""Count agent use from the trace.md files that `brandworld run` writes.

This is how the weekly usage numbers are gathered in practice. The system does not record
who ran a job, so the team convention is one folder per person:

    brandworld run --trend "Calm" --out outputs/aisha

Each run folder holds a trace.md. This script reads every one under a folder and counts:
trends steps, concept steps (first drafts, not revisions), synthetic test steps, brief steps
(first drafts), briefs released (status complete) and brand-check blocks.

Run: python rollout/07-measurement/count_traces.py outputs
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

PATTERNS = {
    "trends_uses": re.compile(r"^\d+\. trend-scan:", re.M),
    "concepts_uses": re.compile(r"^\d+\. concept-development: (?!revised)", re.M),
    "synthetic_test_uses": re.compile(r"^\d+\. synthetic-audience-test:", re.M),
    "brief_uses": re.compile(r"^\d+\. brief-writer: (?!revised)", re.M),
    "brand_check_blocks": re.compile(r"^\d+\. brand-check on \w+: BLOCKED", re.M),
}
COMPLETE = re.compile(r"Status: \*\*complete\*\*")
FIELDS = [*PATTERNS, "briefs_produced"]


def count_trace(text: str) -> Counter:
    counts = Counter({key: len(p.findall(text)) for key, p in PATTERNS.items()})
    counts["briefs_produced"] = 1 if COMPLETE.search(text) and counts["brief_uses"] else 0
    return counts


def count_folder(root: Path) -> dict[str, Counter]:
    """Totals per person, where the person is the first folder under root."""
    totals: dict[str, Counter] = {}
    for trace in sorted(root.rglob("trace.md")):
        rel = trace.relative_to(root).parts
        person = rel[0] if len(rel) > 2 else "(no name folder)"
        totals.setdefault(person, Counter()).update(count_trace(trace.read_text("utf-8")))
    return totals


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Count agent use from trace.md files.")
    parser.add_argument("folder", help="Outputs folder, one sub-folder per person")
    args = parser.parse_args(argv)
    totals = count_folder(Path(args.folder))
    writer = csv.writer(sys.stdout)
    writer.writerow(["name", *FIELDS])
    for person, counts in totals.items():
        writer.writerow([person, *(counts[f] for f in FIELDS)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
