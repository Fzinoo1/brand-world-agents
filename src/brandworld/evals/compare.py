"""Compare human review scores with judge scores.

    python -m brandworld.evals.compare [--human eval/human_review.csv] [--judge eval/results/judge_scores.csv]

Reports, over (case, criterion) pairs scored by both: mean absolute difference, exact
agreement, agreement within one point, and Spearman's rank correlation."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from .. import config


def read_scores(path: Path, column: str) -> dict[tuple[str, str], float]:
    out = {}
    with Path(path).open(newline="") as fh:
        for row in csv.DictReader(fh):
            value = (row.get(column) or "").strip()
            if value:
                out[(row["case_id"], row["criterion"])] = float(value)
    return out


def _ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(a: list[float], b: list[float]) -> float | None:
    if len(a) < 3:
        return None
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=True))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return round(cov / (va * vb), 3) if va and vb else None


def agreement(human: dict, judge: dict) -> dict:
    keys = sorted(set(human) & set(judge))
    if not keys:
        return {"pairs": 0}
    h = [human[k] for k in keys]
    j = [judge[k] for k in keys]
    diffs = [abs(x - y) for x, y in zip(h, j, strict=True)]
    by_crit: dict[str, list[float]] = {}
    for k, d in zip(keys, diffs, strict=True):
        by_crit.setdefault(k[1], []).append(d)
    return {
        "pairs": len(keys),
        "mean_abs_diff": round(sum(diffs) / len(diffs), 3),
        "exact_agreement": round(sum(d == 0 for d in diffs) / len(diffs), 3),
        "within_one": round(sum(d <= 1 for d in diffs) / len(diffs), 3),
        "spearman": spearman(h, j),
        "mean_abs_diff_by_criterion": {
            c: round(sum(v) / len(v), 3) for c, v in sorted(by_crit.items())
        },
        "mean_human": round(sum(h) / len(h), 3),
        "mean_judge": round(sum(j) / len(j), 3),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--human", default=str(config.EVAL_DIR / "human_review.csv"))
    parser.add_argument("--judge", default=str(config.EVAL_DIR / "results" / "judge_scores.csv"))
    args = parser.parse_args(argv)
    result = agreement(
        read_scores(Path(args.human), "human_score"), read_scores(Path(args.judge), "judge_score")
    )
    if not result["pairs"]:
        print("No overlapping scores. Run `make eval` first, then fill in the review sheet.")
        return 1
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
