"""Concept agent: three campaign concepts (functional, emotional, cultural) from one trend."""

from __future__ import annotations

import re

from ..knowledge import KnowledgeBase, tokens
from ..llm import Model
from ..schemas import BrandCheckResult, Citation, Concept, ConceptSet, Trend
from .brand_check import sanitise_obj
from .common import cite, clean_citations, context_block

ROUTE_PROOFS = {
    "functional": ["refill-price", "letterbox", "plant-surfactants"],
    "emotional": ["bottle-life", "refill-plastic", "letterbox"],
    "cultural": ["refill-plastic", "letterbox", "bottle-life"],
}
ROUTE_VALUES = {
    "functional": "Practical honesty",
    "emotional": "Calm home",
    "cultural": "Small habits, big totals",
}
PROOF_LINES = {
    "refill-price": "Costs less per wash than the bottle it replaces.",
    "letterbox": "Refills that fit through your letterbox.",
    "plant-surfactants": "Plant-derived cleaning, tested on real kitchens.",
    "bottle-life": "Keep the bottle. Refill the habit.",
    "refill-plastic": "Same clean, 80% less plastic per refill.",
}
VISUALS = {
    "functional": "Close-up of hands doing the ten-second refill pour in daylight, bottle shown whole.",
    "emotional": "The fern green bottle left out on a calm, sunlit worktop with chalk tones and space around it.",
    "cultural": "A year of empty refill pouches stacked by a front door letterbox, one marigold accent.",
}


NAMES = {
    ("functional", "refill-price"): "Cheaper by the wash",
    ("functional", "letterbox"): "Never run out",
    ("functional", "plant-surfactants"): "Tested on real kitchens",
    ("emotional", "bottle-life"): "The bottle you keep",
    ("emotional", "refill-plastic"): "Lighter on the bin",
    ("emotional", "letterbox"): "Refills on the doormat",
    ("cultural", "refill-plastic"): "A year of refills",
    ("cultural", "letterbox"): "The letterbox habit",
    ("cultural", "bottle-life"): "Five years, one bottle",
}


def trend_phrase(title: str) -> str:
    """The trend title as a phrase that can sit inside a sentence."""
    phrase = re.sub(r"[!?.:;,]+$", "", " ".join(title.split())).strip()
    if phrase[:2].isupper():
        return phrase or "everyday cleaning"
    return (phrase[:1].lower() + phrase[1:]) or "everyday cleaning"


def _pick_proofs(trend: Trend, kb: KnowledgeBase) -> dict[str, str]:
    claims = kb.proof_points
    trend_tokens = set(tokens(f"{trend.title} {trend.summary} {trend.implication}"))
    used: set[str] = set()
    picks = {}
    for route, options in ROUTE_PROOFS.items():
        ranked = sorted(
            (p for p in options if p not in used),
            key=lambda p: (-len(trend_tokens & set(tokens(claims[p]))), options.index(p)),
        )
        picks[route] = ranked[0]
        used.add(ranked[0])
    return picks


def _stub_concepts(trend: Trend, kb: KnowledgeBase) -> ConceptSet:
    topic = trend_phrase(trend.title)
    proofs = _pick_proofs(trend, kb)
    claims = kb.proof_points
    insight_hits = kb.search(f"{trend.title} {trend.summary}", k=1, prefix="knowledge/category/")
    insight = insight_hits[0][0].section
    world_cite = Citation(source="knowledge/brand/world.yaml", section="proof_points")
    templates = {
        "functional": (
            NAMES[("functional", proofs["functional"])],
            f"Take the trend '{topic}' and show how a Fernlow refill fits into it without extra "
            "effort. Lead with the practical facts so the switch feels like less work, not more.",
        ),
        "emotional": (
            NAMES[("emotional", proofs["emotional"])],
            f"Use the trend '{topic}' to frame cleaning as a small ritual of care for the home. "
            "The bottle you keep becomes part of a calmer kitchen.",
        ),
        "cultural": (
            NAMES[("cultural", proofs["cultural"])],
            f"Join the conversation around '{topic}' by making the repeat refill the hero: one "
            "small habit that adds up over a year. Invite people to count their refills.",
        ),
    }
    concepts = []
    for i, (route, (name, idea)) in enumerate(templates.items(), start=1):
        proof = proofs[route]
        style = kb.search(f"{route} {VISUALS[route]}", k=1, prefix="knowledge/brand/visual")
        tone = kb.search(f"{name} {idea}", k=1, prefix="knowledge/brand/tone")
        concepts.append(
            Concept(
                id=f"c{i}",
                name=name,
                route=route,  # type: ignore[arg-type]
                idea=idea,
                line=PROOF_LINES[proof],
                visual=VISUALS[route],
                proof_point=proof,
                why_it_fits=(
                    f"Rests on the proof point '{claims[proof]}' and the value "
                    f"'{ROUTE_VALUES[route]}'. Draws on the category insight '{insight}'."
                ),
                citations=[world_cite, *cite(insight_hits + style + tone)],
            )
        )
    return ConceptSet(trend_id=trend.id, concepts=concepts)


def _finalise(result: ConceptSet, trend: Trend, kb: KnowledgeBase) -> ConceptSet:
    fallback = _stub_concepts(trend, kb)
    for concept, fb in zip(result.concepts, fallback.concepts, strict=True):
        concept.citations = clean_citations(concept.citations, kb, fb.citations)
        if concept.proof_point not in kb.proof_points:
            concept.proof_point = fb.proof_point
    result.trend_id = trend.id
    return result


def run(model: Model, kb: KnowledgeBase, trend: Trend) -> ConceptSet:
    hits = kb.search(f"{trend.title} {trend.summary} {trend.implication}", k=8)
    prompt = (
        "Skill: concept-development.\nWrite exactly three campaign concepts for Fernlow from this "
        "trend: one functional, one emotional, one cultural route, ids c1, c2, c3. Each must rest "
        f"on one proof point id from: {list(kb.proof_points)}. Follow the tone and visual rules.\n\n"
        f"TREND: {trend.title}. {trend.summary} {trend.implication}\n\nKNOWLEDGE:\n{context_block(hits)}"
    )
    result = model.structured(
        "concept-development", prompt, ConceptSet, lambda: _stub_concepts(trend, kb)
    )
    return _finalise(result, trend, kb)


def revise(
    model: Model, kb: KnowledgeBase, trend: Trend, concepts: ConceptSet, check: BrandCheckResult
) -> ConceptSet:
    problems = "\n".join(
        f"- {v.field}: '{v.found}' breaks {v.rule} ({v.reason})" for v in check.violations
    )
    prompt = (
        "Skill: concept-development (revise).\nRewrite these concepts so they pass the brand check. "
        f"Change only what is needed.\n\nVIOLATIONS:\n{problems}\n\nCONCEPTS:\n{concepts.model_dump_json(indent=1)}"
    )

    def stub() -> ConceptSet:
        return ConceptSet.model_validate(sanitise_obj(concepts.model_dump(), kb))

    return _finalise(model.structured("concept-revise", prompt, ConceptSet, stub), trend, kb)
