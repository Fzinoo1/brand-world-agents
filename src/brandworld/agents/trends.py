"""Trends agent: a folder of synthetic trend notes in, ranked trends for the brand out."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from ..knowledge import KnowledgeBase, tokens
from ..llm import Model
from ..schemas import Trend, TrendReport, TrendScores
from .common import cite, clean_citations, context_block, first_sentence, keywords

WEIGHTS = {"fit": 0.45, "reach": 0.30, "momentum": 0.25}
SEED_ID = "seed"


@dataclass
class TrendNote:
    id: str
    title: str
    momentum: int
    tags: list[str]
    body: str
    source: str

    @property
    def text(self) -> str:
        return f"{self.title}. {' '.join(self.tags)}. {self.body}"


def load_notes(folder: Path) -> list[TrendNote]:
    notes = []
    for path in sorted(Path(folder).glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
        meta = yaml.safe_load(match.group(1)) if match else {}
        body = raw[match.end() :].strip() if match else raw.strip()
        notes.append(
            TrendNote(
                id=meta.get("id", path.stem),
                title=meta.get("title", path.stem.replace("-", " ").title()),
                momentum=int(meta.get("momentum", 3)),
                tags=list(meta.get("tags", [])),
                body=" ".join(body.split()),
                source=path.as_posix(),
            )
        )
    return notes


def seed_note(text: str) -> TrendNote:
    words = keywords(text, limit=6)
    title = text.strip().rstrip(".")
    title = title[0].upper() + title[1:] if title else "User trend"
    return TrendNote(SEED_ID, title, 3, words, text.strip(), "user input")


def _brand_vocab(kb: KnowledgeBase) -> set[str]:
    vocab: set[str] = set()
    for chunk in kb.chunks:
        if chunk.source.startswith(("knowledge/brand/world", "knowledge/category/")):
            vocab.update(tokens(chunk.text))
    return vocab


def _segment_vocab(segment: dict) -> set[str]:
    fields = [
        segment["summary"],
        *segment["needs"],
        *segment["motivations"],
        *KnowledgeBase.hook_texts(segment),
    ]
    return set(tokens(" ".join(fields)))


def score_note(note: TrendNote, kb: KnowledgeBase, brand_vocab: set[str]) -> TrendScores:
    tag_tokens = {t for tag in note.tags for t in tokens(tag)} | set(tokens(note.title))
    fit = len(tag_tokens & brand_vocab) / len(tag_tokens) if tag_tokens else 0.0
    note_tokens = set(tokens(note.text))
    reach = sum(1 for seg in kb.segments if note_tokens & _segment_vocab(seg)) / len(kb.segments)
    momentum = note.momentum / 5
    total = WEIGHTS["fit"] * fit + WEIGHTS["reach"] * reach + WEIGHTS["momentum"] * momentum
    return TrendScores(
        fit=round(fit, 3), reach=round(reach, 3), momentum=round(momentum, 3), total=round(total, 3)
    )


def _stub_report(notes: list[TrendNote], kb: KnowledgeBase, selected: str | None) -> TrendReport:
    vocab = _brand_vocab(kb)
    trends = []
    for note in notes:
        hits = kb.search(note.text, k=3, prefix="knowledge/category/")
        brand_hits = kb.search(note.text, k=1, prefix="knowledge/brand/world")
        insight = hits[0][0]
        implication = (
            f"Connects to the category insight '{insight.section}'. "
            f"For Fernlow this means: {first_sentence(insight.text.split('. ', 1)[-1])}"
        )
        trends.append(
            Trend(
                id=note.id,
                title=note.title,
                summary=first_sentence(note.body),
                implication=implication,
                scores=score_note(note, kb, vocab),
                citations=cite(hits[:2] + brand_hits),
            )
        )
    trends.sort(key=lambda t: (-t.scores.total, t.id))
    chosen = selected if selected and any(t.id == selected for t in trends) else trends[0].id
    return TrendReport(trends=trends, selected_trend_id=chosen)


def run(model: Model, kb: KnowledgeBase, notes_dir: Path, seed: str | None = None) -> TrendReport:
    notes = load_notes(notes_dir)
    if seed:
        notes.append(seed_note(seed))
    selected = SEED_ID if seed else None
    context = context_block(kb.search(" ".join(n.text for n in notes), k=8))
    prompt = (
        "Skill: trend-scan.\nRank these trend notes for Fernlow. Score fit, reach and momentum "
        f"from 0 to 1 and total = {WEIGHTS}. Use the note ids as trend ids. "
        f"Set selected_trend_id to '{selected}' if given, else the top trend.\n\n"
        f"Selected: {selected}\n\nNOTES:\n"
        + "\n".join(
            f"- id={n.id} momentum={n.momentum} tags={n.tags}: {n.title}. {n.body}" for n in notes
        )
        + f"\n\nKNOWLEDGE:\n{context}"
    )
    report = model.structured(
        "trend-scan", prompt, TrendReport, lambda: _stub_report(notes, kb, selected)
    )
    fallback = _stub_report(notes, kb, selected)
    fb = {t.id: t.citations for t in fallback.trends}
    for trend in report.trends:
        trend.citations = clean_citations(
            trend.citations, kb, fb.get(trend.id, fallback.trends[0].citations)
        )
    report.trends.sort(key=lambda t: (-t.scores.total, t.id))
    if not any(t.id == report.selected_trend_id for t in report.trends):
        report.selected_trend_id = report.trends[0].id
    return report
