from brandworld.agents.brand_check import brand_check, check_text, sanitise


def rules_found(result):
    return {v.rule for v in result.violations}


def test_clean_copy_passes(kb):
    result = check_text([("line", "Keep the bottle. Refill the habit.")], kb)
    assert result.passed and not result.violations


def test_hype_and_claims_blocked(kb):
    result = check_text([("idea", "A revolutionary, chemical-free clean")], kb)
    assert not result.passed
    assert {"BR-01", "BR-02"} <= rules_found(result)


def test_em_dash_blocked(kb):
    assert "BR-04" in rules_found(check_text([("idea", "Refill — then relax")], kb))


def test_exclamation_only_blocked_in_headlines(kb):
    assert "BR-05" in rules_found(check_text([("line", "Refill now!")], kb))
    assert check_text([("idea", "We love it!")], kb).passed


def test_american_spelling_blocked(kb):
    assert "BR-06" in rules_found(check_text([("idea", "Pick your favorite color")], kb))


def test_unlisted_percentage_blocked_listed_allowed(kb):
    assert "BR-07" in rules_found(check_text([("idea", "Cuts plastic by 95%")], kb))
    assert check_text([("idea", "80% less plastic per refill")], kb).passed


def test_term_match_respects_word_boundaries(kb):
    # "ultimately" is not the banned word "ultimate"
    assert check_text([("idea", "Ultimately it is about habit")], kb).passed


def test_check_walks_nested_models_and_skips_citations(kb):
    obj = {"concepts": [{"name": "Fine", "citations": [{"source": "revolutionary.md"}]}]}
    assert brand_check(obj, kb).passed


def test_sanitise_fixes_what_check_blocks(kb):
    bad = "Revolutionary zero waste refills — your favorite 95% upgrade!"
    fixed = sanitise(bad, kb)
    assert check_text([("line", fixed)], kb).passed
