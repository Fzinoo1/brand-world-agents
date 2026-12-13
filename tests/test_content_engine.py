from brandworld import config
from brandworld.content_engine import (
    group_audience,
    load_panel,
    nearest_segment,
    run_content_engine,
)


def test_panel_is_synthetic_and_sized():
    rows = load_panel(config.PANEL_CSV)
    assert len(rows) == 120


def test_nearest_segment_recovers_obvious_profiles(kb):
    saver = {
        "price_sensitivity": 5,
        "eco_motivation": 1,
        "convenience_need": 3,
        "design_interest": 1,
        "scepticism": 5,
    }
    assert nearest_segment(saver, kb.segments) == "sceptical-savers"


def test_grouping_shares_sum_to_one(kb):
    groups = group_audience(load_panel(config.PANEL_CSV), kb)
    assert len(groups) == 4
    assert abs(sum(g.share for g in groups) - 1) < 0.01
    assert all(g.formats for g in groups)


def test_content_engine_end_to_end(tmp_path):
    result = run_content_engine(config.PANEL_CSV, tmp_path)
    assert result["state"]["status"] == "complete"
    folder = result["folder"]
    for name in ("audience-groups.md", "brief.md", "content-matrix.md"):
        assert (folder / name).exists()
    rows = result["state"]["brief_package"]["matrix"]["rows"]
    top = result["groups"][0]
    assert {r["format"] for r in rows if r["segment_id"] == top.segment_id} <= set(top.formats)
