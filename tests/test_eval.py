import copy

from brandworld.evals.checks import CRITERIA, jaccard, score_case
from brandworld.evals.compare import agreement, spearman
from brandworld.evals.runner import compare_to_baseline, load_cases


def test_at_least_twenty_cases_with_unique_ids():
    cases = load_cases()
    assert len(cases) >= 20
    assert len({c["id"] for c in cases}) == len(cases)
    assert any("adversarial" in c["tags"] for c in cases)


def test_scores_in_range(full_run, kb):
    scored = score_case(full_run, load_cases()[0], kb)
    assert set(scored["scores"]) == set(CRITERIA)
    assert all(0 <= v <= 1 for v in scored["scores"].values())


def test_on_brand_check_catches_injected_violation(full_run, kb):
    bad = copy.deepcopy(full_run)
    bad["brief_package"]["brief"]["proposition"] = "The ultimate revolutionary clean!"
    case = {"forbidden_terms": []}
    assert (
        score_case(bad, case, kb)["scores"]["on_brand"]
        < score_case(full_run, case, kb)["scores"]["on_brand"]
    )


def test_grounded_check_catches_invented_citation(full_run, kb):
    bad = copy.deepcopy(full_run)
    bad["concepts"]["concepts"][0]["citations"] = [
        {"source": "knowledge/made-up.md", "section": None}
    ]
    case = {"must_cite": []}
    assert (
        score_case(bad, case, kb)["scores"]["grounded"]
        < score_case(full_run, case, kb)["scores"]["grounded"]
    )


def test_distinct_check_catches_duplicates(full_run, kb):
    dup = copy.deepcopy(full_run)
    first = dup["concepts"]["concepts"][0]
    for c in dup["concepts"]["concepts"][1:]:
        c.update({k: first[k] for k in ("name", "idea", "line", "visual")})
    assert score_case(dup, {}, kb)["scores"]["distinct"] == 0.0
    assert jaccard({"a"}, {"a"}) == 1.0


def test_baseline_gate_flags_drops():
    run = {
        "model": "stub",
        "aggregate": {"on_brand": 0.9},
        "cases": [{"id": "x", "scores": {"on_brand": 0.5}}],
    }
    base = {"stub": {"aggregate": {"on_brand": 1.0}, "cases": {"x": {"on_brand": 0.6}}}}
    problems = compare_to_baseline(run, base)
    assert len(problems) == 2
    assert (
        compare_to_baseline(
            run, {"stub": {"aggregate": {"on_brand": 0.9}, "cases": {"x": {"on_brand": 0.5}}}}
        )
        == []
    )


def test_agreement_metrics():
    human = {("a", "x"): 4, ("b", "x"): 2, ("c", "x"): 5}
    judge = {("a", "x"): 4, ("b", "x"): 3, ("c", "x"): 5}
    result = agreement(human, judge)
    assert result["pairs"] == 3
    assert result["exact_agreement"] == round(2 / 3, 3)
    assert result["within_one"] == 1.0
    assert spearman([1, 2, 3], [1, 2, 3]) == 1.0
