from brandworld.knowledge import cosine, tokens, trigrams


def test_loads_all_knowledge_files(kb):
    sources = set(kb.docs)
    assert "knowledge/brand/world.yaml" in sources
    assert "knowledge/brand/tone-of-voice.md" in sources
    assert "knowledge/brand/visual-rules.md" in sources
    assert "knowledge/category/insights.md" in sources
    assert len([s for s in sources if s.startswith("knowledge/audiences/")]) == 4


def test_four_segments_have_centroids_and_hooks(kb):
    for seg in kb.segments:
        assert set(seg["centroid"]) == {
            "price_sensitivity",
            "eco_motivation",
            "convenience_need",
            "design_interest",
            "scepticism",
        }
        assert seg["message_hooks"] and seg["preferred_formats"]
        assert seg["synthetic"] is True


def test_markdown_is_chunked_by_heading(kb):
    sections = {c.section for c in kb.get("knowledge/category/insights.md").chunks}
    assert {"Refill intention gap", "Greenwashing fatigue", "Price per use"} <= sections


def test_search_returns_sources_and_is_deterministic(kb):
    first = kb.search("cost per wash for budget shoppers", k=4)
    second = kb.search("cost per wash for budget shoppers", k=4)
    assert first == second
    assert all(chunk.source.startswith("knowledge/") for chunk, _ in first)
    assert any(c.section == "Price per use" or "sceptical" in c.source for c, _ in first)


def test_search_prefix_filters(kb):
    hits = kb.search("calm kitchen", k=3, prefix="knowledge/audiences/")
    assert hits and all(c.source.startswith("knowledge/audiences/") for c, _ in hits)


def test_hybrid_dense_part_matches_word_variants():
    # character trigrams link "refilling" and "refill" where exact word match would not
    assert cosine(trigrams("refilling"), trigrams("refill")) > 0.5
    assert tokens("The bottles are refilled") == ["bottle", "refilled"]


def test_proof_points_loaded(kb):
    assert "refill-plastic" in kb.proof_points
    assert "80%" in kb.proof_points["refill-plastic"]
