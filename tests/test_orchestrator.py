import pytest

from brandworld.agents import concepts as concept_agent
from brandworld.orchestrator import eligible_steps, run_flow


def test_full_run_completes_with_gates_in_order(full_run):
    assert full_run["status"] == "complete"
    steps = [t.split(":")[0] for t in full_run["trace"] if not t.startswith("router")]
    assert steps == [
        "trend-scan",
        "concept-development",
        "brand-check on concepts",
        "synthetic-audience-test",
        "human-approval",
        "brief-writer",
        "brand-check on brief",
        "finish",
    ]


def test_router_logs_every_decision(full_run):
    assert sum(t.startswith("router") for t in full_run["trace"]) == 8


def test_rejection_stops_before_brief():
    state = run_flow("Calm", approve_fn=lambda payload: False, db_path=":memory:")
    assert state["status"] == "rejected"
    assert not state.get("brief_package")


def test_approval_payload_shows_synthetic_label():
    seen = {}

    def approve(payload):
        seen.update(payload)
        return True

    run_flow("Calm", approve_fn=approve, db_path=":memory:")
    assert seen["label"].startswith("SYNTHETIC")
    assert seen["concept_id"] in {"c1", "c2", "c3"}


def test_off_brand_trend_is_revised_then_passes():
    state = run_flow("Revolutionary zero waste cleaning!", auto_approve=True, db_path=":memory:")
    assert state["status"] == "complete"
    assert state["concept_revisions"] == 1
    assert any("BLOCKED" in t for t in state["trace"])


def test_unfixable_output_is_blocked(monkeypatch):
    # A reviser that changes nothing: the gate must stop the run and release no brief.
    monkeypatch.setattr(concept_agent, "revise", lambda model, kb, trend, cs, check: cs)
    state = run_flow("Revolutionary cleaning", auto_approve=True, db_path=":memory:")
    assert state["status"] == "blocked"
    assert not state.get("brief_package")


def test_checkpoint_persists_to_sqlite(tmp_path):
    db = tmp_path / "cp.sqlite"
    run_flow("Calm", auto_approve=True, db_path=db, thread_id="t1")
    from brandworld.knowledge import load_knowledge
    from brandworld.llm import StubModel
    from brandworld.orchestrator import build_graph, open_checkpointer

    saver = open_checkpointer(db)
    app = build_graph(StubModel(), load_knowledge(), saver)
    snap = app.get_state({"configurable": {"thread_id": "t1"}})
    assert snap.values["status"] == "complete"
    assert snap.values["brief_package"]


def test_paused_run_can_resume_from_checkpoint(tmp_path):
    from langgraph.types import Command

    from brandworld.knowledge import load_knowledge
    from brandworld.llm import StubModel
    from brandworld.orchestrator import build_graph, open_checkpointer

    db = tmp_path / "cp.sqlite"
    cfg = {"configurable": {"thread_id": "pause"}}
    app = build_graph(StubModel(), load_knowledge(), open_checkpointer(db))
    first = app.invoke(
        {"trend_input": "Calm", "notes_dir": "data/trend_notes", "steps": 0, "trace": []}, cfg
    )
    assert "__interrupt__" in first
    # a fresh graph and connection, as if the process restarted
    app2 = build_graph(StubModel(), load_knowledge(), open_checkpointer(db))
    done = app2.invoke(Command(resume=True), cfg)
    assert done["status"] == "complete"


@pytest.mark.parametrize(
    "state,expected",
    [
        ({}, "trend-scan"),
        ({"trend_report": {"x": 1}}, "concept-development"),
        ({"trend_report": {"x": 1}, "concepts": {"x": 1}, "concept_check": None}, "brand-check"),
        ({"status": "blocked"}, "finish"),
    ],
)
def test_router_eligibility(state, expected):
    assert eligible_steps(state)[0][0] == expected
