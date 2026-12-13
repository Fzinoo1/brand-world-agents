from brandworld import config
from brandworld.agents import brief, concepts, testing, trends
from brandworld.schemas import SYNTHETIC_LABEL


def _trend(stub, kb, seed="Budget creators comparing cost per wash"):
    report = trends.run(stub, kb, config.TREND_NOTES_DIR, seed)
    return report, next(t for t in report.trends if t.id == report.selected_trend_id)


def test_trends_ranked_and_cited(stub, kb):
    report = trends.run(stub, kb, config.TREND_NOTES_DIR)
    totals = [t.scores.total for t in report.trends]
    assert totals == sorted(totals, reverse=True)
    assert len(report.trends) == 8
    assert report.selected_trend_id == report.trends[0].id
    for t in report.trends:
        assert t.citations and all(kb.exists(c.source) for c in t.citations)


def test_seed_trend_is_selected(stub, kb):
    report, trend = _trend(stub, kb)
    assert report.selected_trend_id == "seed"
    assert len(report.trends) == 9


def test_concepts_three_distinct_routes_with_valid_proofs(stub, kb):
    _, trend = _trend(stub, kb)
    cs = concepts.run(stub, kb, trend)
    assert [c.route for c in cs.concepts] == ["functional", "emotional", "cultural"]
    assert len({c.proof_point for c in cs.concepts}) == 3
    assert all(c.proof_point in kb.proof_points for c in cs.concepts)
    assert all(c.citations for c in cs.concepts)


def test_synthetic_test_is_labelled_and_complete(stub, kb):
    _, trend = _trend(stub, kb)
    cs = concepts.run(stub, kb, trend)
    report = testing.run(stub, kb, cs)
    assert report.label == SYNTHETIC_LABEL
    assert len(report.scores) == 12
    assert all(1 <= s.score <= 5 and s.reasons for s in report.scores)
    assert any("not" in c.lower() and "research" in c.lower() for c in report.caveats)
    best = max(report.averages, key=lambda a: a.average).average
    assert (
        next(a for a in report.averages if a.concept_id == report.recommended_concept_id).average
        == best
    )


def test_brief_and_matrix(stub, kb):
    _, trend = _trend(stub, kb)
    cs = concepts.run(stub, kb, trend)
    report = testing.run(stub, kb, cs)
    pkg = brief.run(stub, kb, cs.concepts[0], trend, report)
    assert len(pkg.brief.proposition.split()) <= brief.MAX_PROPOSITION_WORDS
    assert set(pkg.brief.reasons_to_believe) <= set(kb.proof_points.values())
    assert {r.segment_id for r in pkg.matrix.rows} == {s["id"] for s in kb.segments}
    assert pkg.brief.citations and pkg.matrix.citations


def test_stub_model_is_deterministic(stub, kb):
    _, trend = _trend(stub, kb)
    assert concepts.run(stub, kb, trend) == concepts.run(stub, kb, trend)
