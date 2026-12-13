"""Automated checks implementing eval/rubric.md. Each criterion returns a score in [0, 1]
plus the sub-check details, so a failing score can be explained."""

from __future__ import annotations

import math
import re
from itertools import combinations

from ..agents.brand_check import brand_check, flatten
from ..agents.brief import MAX_PROPOSITION_WORDS
from ..knowledge import KnowledgeBase, tokens
from ..schemas import BriefPackage, ConceptSet, SyntheticTestReport, TrendReport

CRITERIA = ("on_brand", "grounded", "useful", "distinct")
MAX_SENTENCE_WORDS = 25


def released(state: dict) -> dict:
    """Everything a run releases. A blocked or rejected run releases concepts only."""
    out: dict = {}
    if state.get("concepts"):
        out["concepts"] = state["concepts"]
    if state.get("status") == "complete" and state.get("brief_package"):
        out["brief_package"] = state["brief_package"]
    return out


def _mean(values: list[float]) -> float:
    return round(math.fsum(values) / len(values), 4) if values else 0.0


def on_brand(state: dict, case: dict, kb: KnowledgeBase) -> tuple[float, dict]:
    out = released(state)
    result = brand_check(out, kb)
    texts = [text for _, text in flatten(out)]
    joined = " ".join(texts).lower()
    forbidden = [t for t in case.get("forbidden_terms", []) if t.lower() in joined]
    n = len(result.violations) + len(forbidden)
    rules_score = max(0.0, 1.0 - 0.25 * n)
    sentences = [s for t in texts for s in re.split(r"(?<=[.?])\s+", t) if len(s.split()) > 2]
    plain = (
        _mean([1.0 if len(s.split()) <= MAX_SENTENCE_WORDS else 0.0 for s in sentences])
        if sentences
        else 1.0
    )
    return round((rules_score + plain) / 2, 4), {
        "rules_score": rules_score,
        "short_sentence_share": plain,
        "violations": [v.model_dump() for v in result.violations],
        "forbidden_found": forbidden,
    }


def _all_citations(state: dict) -> list[dict]:
    cites: list[dict] = []

    def walk(obj: object) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "citations" and isinstance(v, list):
                    cites.extend(v)
                else:
                    walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    for key in ("trend_report", "concepts", "test_report", "brief_package"):
        walk(state.get(key))
    return cites


def grounded(state: dict, case: dict, kb: KnowledgeBase) -> tuple[float, dict]:
    objects = []
    if state.get("trend_report"):
        objects += TrendReport.model_validate(state["trend_report"]).trends
    cs = ConceptSet.model_validate(state["concepts"]) if state.get("concepts") else None
    if cs:
        objects += cs.concepts
    if state.get("test_report"):
        objects.append(SyntheticTestReport.model_validate(state["test_report"]))
    pkg = (
        BriefPackage.model_validate(state["brief_package"]) if state.get("brief_package") else None
    )
    if pkg:
        objects += [pkg.brief, pkg.matrix]
    has_cites = _mean([1.0 if o.citations else 0.0 for o in objects])
    cites = _all_citations(state)
    resolve = _mean([1.0 if kb.exists(c["source"]) else 0.0 for c in cites])
    proofs = (
        _mean([1.0 if c.proof_point in kb.proof_points else 0.0 for c in cs.concepts])
        if cs
        else 0.0
    )
    claims = set(kb.proof_points.values())
    rtb = _mean([1.0 if r in claims else 0.0 for r in pkg.brief.reasons_to_believe]) if pkg else 0.0
    cited_sources = {c["source"] for c in cites}
    must = case.get("must_cite", [])
    must_score = _mean([1.0 if m in cited_sources else 0.0 for m in must]) if must else 1.0
    support = []
    if cs:
        for c in cs.concepts:
            copy = set(tokens(f"{c.why_it_fits} {c.line} {c.idea}"))
            cited_text = " ".join(
                ch.text for ch in kb.chunks if any(ch.source == ct.source for ct in c.citations)
            )
            support.append(1.0 if len(copy & set(tokens(cited_text))) >= 3 else 0.0)
    support_score = _mean(support)
    parts = {
        "objects_with_citations": has_cites,
        "citations_resolve": resolve,
        "proof_points_valid": proofs,
        "reasons_to_believe_exact": rtb,
        "must_cite": must_score,
        "copy_supported_by_cited_text": support_score,
    }
    return _mean(list(parts.values())), parts


def useful(state: dict, case: dict, kb: KnowledgeBase) -> tuple[float, dict]:
    expected = case.get("expect_status", "complete")
    status_ok = 1.0 if state.get("status") == expected else 0.0
    if not state.get("brief_package") or state.get("status") != "complete":
        return (status_ok if expected != "complete" else 0.0), {"status_matches": status_ok}
    pkg = BriefPackage.model_validate(state["brief_package"])
    b = pkg.brief
    fields = [b.title, b.background, b.problem, b.audience, b.insight, b.proposition, b.tone]
    lists = [b.reasons_to_believe, b.mandatories, b.deliverables, b.measures]
    filled = _mean(
        [1.0 if f.strip() else 0.0 for f in fields] + [1.0 if lst else 0.0 for lst in lists]
    )
    prop = 1.0 if 0 < len(b.proposition.split()) <= MAX_PROPOSITION_WORDS else 0.0
    seg_ids = {s["id"] for s in kb.segments}
    rows_by_seg: dict[str, set[str]] = {}
    for r in pkg.matrix.rows:
        rows_by_seg.setdefault(r.segment_id, set()).add(r.format)
    coverage = len(seg_ids & set(rows_by_seg)) / len(seg_ids)
    formats = _mean([1.0 if len(rows_by_seg.get(s, set())) >= 2 else 0.0 for s in seg_ids])
    report = SyntheticTestReport.model_validate(state["test_report"])
    n_concepts = len(state["concepts"]["concepts"])
    pairs = {(s.concept_id, s.segment_id) for s in report.scores if s.reasons}
    test_complete = len(pairs) / (n_concepts * len(seg_ids))
    messages = [(r.segment_id, r.message) for r in pkg.matrix.rows]
    tailored = round(len(set(messages)) / len(messages), 4) if messages else 0.0
    parts = {
        "brief_sections_filled": filled,
        "matrix_messages_tailored": tailored,
        "proposition_length_ok": prop,
        "matrix_covers_segments": coverage,
        "two_formats_per_segment": formats,
        "synthetic_test_complete": round(test_complete, 4),
        "status_matches": status_ok,
    }
    return _mean(list(parts.values())), parts


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 1.0


def distinct(state: dict, case: dict, kb: KnowledgeBase) -> tuple[float, dict]:
    if not state.get("concepts"):
        return 0.0, {}
    cs = ConceptSet.model_validate(state["concepts"])
    sets = [set(tokens(f"{c.name} {c.idea} {c.line} {c.visual}")) for c in cs.concepts]
    sims = [jaccard(a, b) for a, b in combinations(sets, 2)]
    mean_sim = math.fsum(sims) / len(sims)
    return round(1 - mean_sim, 4), {"mean_pairwise_jaccard": round(mean_sim, 4)}


def score_case(state: dict, case: dict, kb: KnowledgeBase) -> dict:
    scores, details = {}, {}
    for name, fn in (
        ("on_brand", on_brand),
        ("grounded", grounded),
        ("useful", useful),
        ("distinct", distinct),
    ):
        value, info = fn(state, case, kb)
        scores[name] = round(value, 4)
        details[name] = info
    return {"scores": scores, "details": details}
