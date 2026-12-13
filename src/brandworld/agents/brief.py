"""Brief agent: a one-page creative brief and a content matrix (audience x format x message)."""

from __future__ import annotations

from ..knowledge import KnowledgeBase, tokens
from ..llm import Model
from ..schemas import (
    BrandCheckResult,
    BriefPackage,
    Citation,
    Concept,
    ContentMatrix,
    CreativeBrief,
    MatrixRow,
    SyntheticTestReport,
    Trend,
)
from .brand_check import sanitise_obj
from .common import cite, clean_citations, context_block, first_sentence
from .concepts import trend_phrase

MAX_PROPOSITION_WORDS = 20

CTAS = {
    "short video": "Watch the ten-second refill",
    "app banner": "Add a refill to your basket",
    "audio": "Search Fernlow refills",
    "carousel": "Swipe to see how we measured it",
    "long read": "Read how the refill system works",
    "podcast ad": "Use the show code for your first refill",
    "static image": "See the bottle in real kitchens",
    "out of home": "Find Fernlow in store",
    "comparison table": "Compare the cost per wash",
    "price promotion": "Try your first refill for less",
}

MANDATORIES = [
    "Show the bottle whole, never cropped",
    "Show the refill pouch with the bottle so the system is clear",
    "Sentence case headlines with no exclamation marks",
    "Only claims that match a proof point in the brand world",
    "Any reference to the synthetic test must be labelled synthetic",
]

MEASURES = [
    "Share of first-time bottle buyers who buy a second refill within 90 days",
    "Recall of the proposition in real post-campaign research",
    "Refill subscription sign-ups by segment",
]


def _ranked_segments(
    concept: Concept, report: SyntheticTestReport, kb: KnowledgeBase
) -> list[dict]:
    score = {s.segment_id: s.score for s in report.scores if s.concept_id == concept.id}
    return sorted(kb.segments, key=lambda s: (-score.get(s["id"], 0), s["id"]))


def _message(hook: str, line: str) -> str:
    """Segment hook plus the campaign line, without saying the same thing twice."""
    if set(tokens(hook)) >= set(tokens(line)) or set(tokens(line)) >= set(tokens(hook)):
        return line if len(line) >= len(hook) else f"{hook}."
    return f"{hook}. {line}"


def _background(trend: Trend) -> str:
    text = f"Fernlow is a refillable home-care brand. The trend '{trend_phrase(trend.title)}' gives us a timely way in."
    if trend_phrase(trend.summary).lower() != trend_phrase(trend.title).lower():
        text += f" {trend.summary}"
    return text


def _proposition(line: str) -> str:
    words = line.split()
    return " ".join(words[:MAX_PROPOSITION_WORDS])


def _stub_package(
    concept: Concept,
    trend: Trend,
    report: SyntheticTestReport,
    kb: KnowledgeBase,
    segment_shares: dict[str, float] | None,
    segment_formats: dict[str, list[str]] | None = None,
) -> BriefPackage:
    ranked = _ranked_segments(concept, report, kb)
    primary, others = ranked[0], ranked[1:]
    insight_hits = kb.search(f"{concept.idea} {trend.title}", k=2, prefix="knowledge/category/")
    tone_hits = kb.search("warm plain-spoken principles", k=1, prefix="knowledge/brand/tone")
    claims = kb.proof_points
    rtb_ids = [concept.proof_point] + [
        p for p in kb.world["positioning"]["reason_to_believe"] if p != concept.proof_point
    ][:2]
    rows: list[MatrixRow] = []
    for seg in ranked:
        share = (segment_shares or {}).get(seg["id"], 0.25)
        n_formats = 3 if share >= 0.25 else 2
        hook = seg["message_hooks"][0].rstrip(".")
        formats = (segment_formats or {}).get(seg["id"]) or seg["preferred_formats"]
        for fmt in formats[:n_formats]:
            rows.append(
                MatrixRow(
                    segment_id=seg["id"],
                    format=fmt,
                    message=_message(hook, concept.line),
                    cta=CTAS.get(fmt, "Find out more about Fernlow refills"),
                )
            )
    deliverables = sorted({r.format for r in rows})
    seg_cites = [
        Citation(source=kb.segment_source(s["id"]), section="message_hooks") for s in ranked
    ]
    brief = CreativeBrief(
        title=f"Fernlow: {concept.name}",
        background=_background(trend),
        problem=(
            "Many people like the idea of refilling but do not do it regularly. "
            f"This campaign has to turn interest in {trend_phrase(trend.title)} into a first refill and then a habit."
        ),
        audience=(
            f"Primary: {primary['title']}. {primary['summary']} "
            f"Also: {', '.join(s['title'] for s in others)}."
        ),
        insight=first_sentence(insight_hits[0][0].text.split(". ", 1)[-1]),
        proposition=_proposition(concept.line),
        reasons_to_believe=[claims[p] for p in rtb_ids],
        tone="Warm, never preachy. Plain-spoken. Quietly witty. Short sentences, British spelling.",
        mandatories=MANDATORIES,
        deliverables=deliverables,
        measures=MEASURES,
        citations=[
            Citation(source="knowledge/brand/world.yaml", section="proof_points"),
            *cite(insight_hits + tone_hits),
            Citation(source="knowledge/brand/visual-rules.md", section="Layout"),
        ],
    )
    matrix = ContentMatrix(rows=rows, citations=seg_cites)
    return BriefPackage(brief=brief, matrix=matrix)


def _finalise(pkg: BriefPackage, fallback: BriefPackage, kb: KnowledgeBase) -> BriefPackage:
    pkg.brief.citations = clean_citations(pkg.brief.citations, kb, fallback.brief.citations)
    pkg.matrix.citations = clean_citations(pkg.matrix.citations, kb, fallback.matrix.citations)
    pkg.brief.proposition = _proposition(pkg.brief.proposition)
    return pkg


def run(
    model: Model,
    kb: KnowledgeBase,
    concept: Concept,
    trend: Trend,
    report: SyntheticTestReport,
    segment_shares: dict[str, float] | None = None,
    segment_formats: dict[str, list[str]] | None = None,
) -> BriefPackage:
    hits = kb.search(f"{concept.idea} {concept.line} {trend.title}", k=8)
    segs = "\n".join(
        f"- {s['id']}: hooks={s['message_hooks']} formats={s['preferred_formats']}"
        for s in kb.segments
    )
    prompt = (
        "Skill: brief-writer.\nWrite a one-page creative brief for the approved concept and a content "
        "matrix with rows for every segment and at least two of its preferred formats. The proposition "
        f"is one sentence of at most {MAX_PROPOSITION_WORDS} words. Reasons to believe must be copied "
        f"exactly from these proof points: {list(kb.proof_points.values())}.\n\n"
        f"CONCEPT:\n{concept.model_dump_json(indent=1)}\n\nTREND: {trend.title}. {trend.summary}\n\n"
        f"SYNTHETIC TEST (not research):\n{report.model_dump_json(indent=1)}\n\nSEGMENTS:\n{segs}\n\n"
        f"KNOWLEDGE:\n{context_block(hits)}"
    )
    fallback = _stub_package(concept, trend, report, kb, segment_shares, segment_formats)
    pkg = model.structured("brief-writer", prompt, BriefPackage, lambda: fallback)
    return _finalise(pkg, fallback, kb)


def revise(
    model: Model, kb: KnowledgeBase, pkg: BriefPackage, check: BrandCheckResult
) -> BriefPackage:
    problems = "\n".join(
        f"- {v.field}: '{v.found}' breaks {v.rule} ({v.reason})" for v in check.violations
    )
    prompt = (
        "Skill: brief-writer (revise).\nFix only the brand-check violations listed.\n\n"
        f"VIOLATIONS:\n{problems}\n\nBRIEF:\n{pkg.model_dump_json(indent=1)}"
    )

    def stub() -> BriefPackage:
        return BriefPackage.model_validate(sanitise_obj(pkg.model_dump(), kb))

    return _finalise(model.structured("brief-revise", prompt, BriefPackage, stub), pkg, kb)
