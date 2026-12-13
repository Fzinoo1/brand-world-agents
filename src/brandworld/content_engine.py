"""Content engine example: synthetic audience CSV -> audience grouping -> brief -> content matrix.

Grouping is nearest-centroid: each respondent is assigned to the segment whose centroid
(in knowledge/audiences/*.yaml) is closest on five 1-5 attitude scores. It is simple and
explainable, which matters more here than squeezing out accuracy."""

from __future__ import annotations

import csv
import math
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from . import config
from .knowledge import KnowledgeBase, load_knowledge
from .llm import Model
from .orchestrator import run_flow
from .render import brief_md, matrix_md
from .schemas import BriefPackage

ATTRS = ("price_sensitivity", "eco_motivation", "convenience_need", "design_interest", "scepticism")


@dataclass
class Group:
    segment_id: str
    title: str
    members: list[str] = field(default_factory=list)
    means: dict[str, float] = field(default_factory=dict)
    formats: list[str] = field(default_factory=list)
    share: float = 0.0


def load_panel(path: Path) -> list[dict]:
    with Path(path).open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    for row in rows:
        for attr in ATTRS:
            row[attr] = float(row[attr])
    return rows


def nearest_segment(row: dict, segments: list[dict]) -> str:
    def dist(seg: dict) -> float:
        return math.sqrt(sum((row[a] - seg["centroid"][a]) ** 2 for a in ATTRS))

    return min(segments, key=lambda s: (dist(s), s["id"]))["id"]


def group_audience(rows: list[dict], kb: KnowledgeBase) -> list[Group]:
    segments = kb.segments
    groups = {s["id"]: Group(s["id"], s["title"]) for s in segments}
    buckets: dict[str, list[dict]] = {s["id"]: [] for s in segments}
    for row in rows:
        seg_id = nearest_segment(row, segments)
        buckets[seg_id].append(row)
        groups[seg_id].members.append(row["respondent_id"])
    for seg_id, members in buckets.items():
        g = groups[seg_id]
        g.share = round(len(members) / len(rows), 3) if rows else 0.0
        if members:
            g.means = {a: round(sum(m[a] for m in members) / len(members), 2) for a in ATTRS}
            counts = Counter(m["preferred_format"] for m in members)
            g.formats = [f for f, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]
    return sorted(groups.values(), key=lambda g: (-g.share, g.segment_id))


def grouping_md(groups: list[Group], n: int) -> str:
    lines = [
        "# Audience grouping (synthetic panel)",
        "",
        f"{n} synthetic respondents grouped by nearest segment centroid. No real people.",
        "",
        "| Segment | Share | Price | Eco | Convenience | Design | Scepticism | Top formats |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for g in groups:
        m = g.means
        lines.append(
            f"| {g.title} | {g.share:.0%} | {m.get('price_sensitivity', 0)} | {m.get('eco_motivation', 0)} | "
            f"{m.get('convenience_need', 0)} | {m.get('design_interest', 0)} | {m.get('scepticism', 0)} | "
            f"{', '.join(g.formats[:3])} |"
        )
    return "\n".join(lines) + "\n"


def run_content_engine(
    csv_path: Path | None = None,
    out_dir: Path | None = None,
    trend: str | None = None,
    model: Model | None = None,
    db_path: str | Path = ":memory:",
) -> dict:
    kb = load_knowledge()
    rows = load_panel(csv_path or config.PANEL_CSV)
    groups = group_audience(rows, kb)
    shares = {g.segment_id: g.share for g in groups}
    formats = {g.segment_id: g.formats for g in groups if g.formats}
    state = run_flow(
        trend,
        auto_approve=True,
        segment_shares=shares,
        segment_formats=formats,
        model=model,
        kb=kb,
        db_path=db_path,
    )
    result = {"groups": groups, "state": state, "folder": None}
    if out_dir is not None:
        folder = Path(out_dir) / "content-engine"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "audience-groups.md").write_text(grouping_md(groups, len(rows)))
        if state.get("status") == "complete":
            pkg = BriefPackage.model_validate(state["brief_package"])
            (folder / "brief.md").write_text(brief_md(pkg))
            (folder / "content-matrix.md").write_text(matrix_md(pkg))
        result["folder"] = folder
    return result
