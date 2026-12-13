"""Orchestrator: a LangGraph state machine that routes between skills.

* A router node picks the next skill from the skills registry (skills whose inputs are ready
  and whose outputs are missing). Brand-check and human approval are gates: when due they
  always run first. With a live model and more than one eligible skill, the model picks;
  otherwise the first eligible skill in registry order is used.
* State is checkpointed to SQLite after every step (LangGraph SqliteSaver), keyed by thread id.
* The graph pauses with interrupt() for human approval before the brief is written.
"""

from __future__ import annotations

import operator
import sqlite3
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from . import config
from .agents import brief as brief_agent
from .agents import concepts as concept_agent
from .agents import testing as testing_agent
from .agents import trends as trends_agent
from .agents.brand_check import brand_check
from .knowledge import KnowledgeBase, load_knowledge
from .llm import Model, StubModel, get_model
from .schemas import BriefPackage, ConceptSet, RouterDecision, SyntheticTestReport, TrendReport
from .skills import load_skills

MAX_REVISIONS = 1
MAX_STEPS = 20


class FlowState(TypedDict, total=False):
    trend_input: str | None
    notes_dir: str
    segment_shares: dict[str, float] | None
    segment_formats: dict[str, list[str]] | None
    trend_report: dict | None
    concepts: dict | None
    concept_check: dict | None
    concept_revisions: int
    test_report: dict | None
    approval: dict | None
    brief_package: dict | None
    brief_check: dict | None
    brief_revisions: int
    status: str | None
    next_step: str | None
    steps: int
    trace: Annotated[list[str], operator.add]


def eligible_steps(state: FlowState) -> tuple[list[str], str]:
    """Return (eligible steps, reason). Gates come first and are returned alone."""
    if state.get("status"):
        return ["finish"], f"status is {state['status']}"
    if state.get("steps", 0) >= MAX_STEPS:
        return ["finish"], "step limit reached"
    # Gates
    if state.get("concepts") and state.get("concept_check") is None:
        return ["brand-check"], "new concepts must pass brand-check"
    if state.get("concept_check") and not state["concept_check"]["passed"]:
        if state.get("concept_revisions", 0) < MAX_REVISIONS:
            return ["concept-development"], "concepts failed brand-check, one revision allowed"
        return ["blocked"], "concepts still fail brand-check after revision"
    if state.get("brief_package") and state.get("brief_check") is None:
        return ["brand-check"], "new brief must pass brand-check"
    if state.get("brief_check") and not state["brief_check"]["passed"]:
        if state.get("brief_revisions", 0) < MAX_REVISIONS:
            return ["brief-writer"], "brief failed brand-check, one revision allowed"
        return ["blocked"], "brief still fails brand-check after revision"
    if state.get("test_report") and state.get("approval") is None:
        return ["human-approval"], "a person must approve before the brief is written"
    if state.get("approval") and not state["approval"].get("approved"):
        return ["rejected"], "the reviewer did not approve"
    # Skills whose inputs are ready and outputs missing, in registry order
    available = {
        "trend_notes": True,
        "trend_report": bool(state.get("trend_report")),
        "concepts": bool(state.get("concepts") and state.get("concept_check"))
        and state["concept_check"]["passed"],
        "test_report": bool(state.get("test_report")),
        "approval": bool(state.get("approval")) and state["approval"].get("approved", False),
        "brief": bool(state.get("brief_package")),
    }
    produced = {
        "trend_report": available["trend_report"],
        "concepts": bool(state.get("concepts")),
        "test_report": available["test_report"],
        "brief": available["brief"],
        "content_matrix": available["brief"],
        "brand_check_result": True,
    }
    ready = []
    for skill in load_skills().values():
        if skill.name == "brand-check":
            continue
        inputs_ok = all(available.get(i, False) for i in skill.inputs)
        outputs_missing = not all(produced.get(o, False) for o in skill.outputs)
        if inputs_ok and outputs_missing:
            ready.append(skill.name)
    if ready:
        return ready, "inputs ready, outputs missing"
    return ["finish"], "all outputs produced and checked"


def build_graph(model: Model, kb: KnowledgeBase, checkpointer: Any | None = None):
    skills = load_skills()

    def router(state: FlowState) -> dict:
        options, reason = eligible_steps(state)
        choice = options[0]
        how = "rule"
        if len(options) > 1 and not isinstance(model, StubModel):
            listing = "\n".join(f"- {n}: {skills[n].description}" for n in options)
            prompt = f"Choose the next skill to run.\nOptions:\n{listing}\nReturn skill and reason."
            decision = model.structured(
                "router",
                prompt,
                RouterDecision,
                lambda: RouterDecision(skill=choice, reason=reason),
            )
            if decision.skill in options:
                choice, reason, how = decision.skill, decision.reason, "model"
        return {
            "next_step": choice,
            "steps": state.get("steps", 0) + 1,
            "trace": [f"router ({how}): {choice} because {reason}"],
        }

    def trend_scan(state: FlowState) -> dict:
        report = trends_agent.run(model, kb, Path(state["notes_dir"]), state.get("trend_input"))
        top = report.trends[0]
        return {
            "trend_report": report.model_dump(),
            "trace": [
                f"trend-scan: ranked {len(report.trends)} trends, top '{top.title}', selected '{report.selected_trend_id}'"
            ],
        }

    def _selected_trend(state: FlowState):
        report = TrendReport.model_validate(state["trend_report"])
        return next(t for t in report.trends if t.id == report.selected_trend_id)

    def concept_development(state: FlowState) -> dict:
        trend = _selected_trend(state)
        if state.get("concept_check") and not state["concept_check"]["passed"]:
            from .schemas import BrandCheckResult

            check = BrandCheckResult.model_validate(state["concept_check"])
            revised = concept_agent.revise(
                model, kb, trend, ConceptSet.model_validate(state["concepts"]), check
            )
            return {
                "concepts": revised.model_dump(),
                "concept_check": None,
                "concept_revisions": state.get("concept_revisions", 0) + 1,
                "trace": [
                    f"concept-development: revised concepts to fix {len(check.violations)} violation(s)"
                ],
            }
        result = concept_agent.run(model, kb, trend)
        names = ", ".join(c.name for c in result.concepts)
        return {"concepts": result.model_dump(), "trace": [f"concept-development: {names}"]}

    def brand_check_node(state: FlowState) -> dict:
        if state.get("brief_package") and state.get("brief_check") is None:
            result = brand_check(state["brief_package"], kb)
            key, label = "brief_check", "brief"
        else:
            result = brand_check(state["concepts"], kb)
            key, label = "concept_check", "concepts"
        found = "; ".join(f"{v.rule} '{v.found}' in {v.field}" for v in result.violations[:5])
        verdict = "passed" if result.passed else f"BLOCKED ({found})"
        return {key: result.model_dump(), "trace": [f"brand-check on {label}: {verdict}"]}

    def synthetic_test(state: FlowState) -> dict:
        report = testing_agent.run(model, kb, ConceptSet.model_validate(state["concepts"]))
        return {
            "test_report": report.model_dump(),
            "trace": [
                f"synthetic-audience-test: recommends {report.recommended_concept_id} ({report.label})"
            ],
        }

    def human_approval(state: FlowState) -> dict:
        report = SyntheticTestReport.model_validate(state["test_report"])
        concepts = ConceptSet.model_validate(state["concepts"])
        chosen = next(c for c in concepts.concepts if c.id == report.recommended_concept_id)
        decision = interrupt(
            {
                "question": "Approve this concept for the brief?",
                "concept_id": chosen.id,
                "concept": chosen.name,
                "line": chosen.line,
                "averages": {a.concept_id: a.average for a in report.averages},
                "label": report.label,
            }
        )
        if isinstance(decision, bool):
            decision = {"approved": decision}
        decision.setdefault("concept_id", chosen.id)
        return {
            "approval": decision,
            "trace": [
                f"human-approval: {'approved' if decision.get('approved') else 'rejected'} {decision['concept_id']}"
            ],
        }

    def brief_writer(state: FlowState) -> dict:
        if state.get("brief_check") and not state["brief_check"]["passed"]:
            from .schemas import BrandCheckResult

            check = BrandCheckResult.model_validate(state["brief_check"])
            pkg = brief_agent.revise(
                model, kb, BriefPackage.model_validate(state["brief_package"]), check
            )
            return {
                "brief_package": pkg.model_dump(),
                "brief_check": None,
                "brief_revisions": state.get("brief_revisions", 0) + 1,
                "trace": [
                    f"brief-writer: revised brief to fix {len(check.violations)} violation(s)"
                ],
            }
        concepts = ConceptSet.model_validate(state["concepts"])
        concept_id = state["approval"].get("concept_id")
        concept = next((c for c in concepts.concepts if c.id == concept_id), concepts.concepts[0])
        report = SyntheticTestReport.model_validate(state["test_report"])
        pkg = brief_agent.run(
            model,
            kb,
            concept,
            _selected_trend(state),
            report,
            state.get("segment_shares"),
            state.get("segment_formats"),
        )
        return {
            "brief_package": pkg.model_dump(),
            "trace": [
                f"brief-writer: brief '{pkg.brief.title}' with {len(pkg.matrix.rows)} matrix rows"
            ],
        }

    def blocked(state: FlowState) -> dict:
        return {"status": "blocked", "trace": ["finish: blocked by brand-check, no brief released"]}

    def rejected(state: FlowState) -> dict:
        return {"status": "rejected", "trace": ["finish: rejected by reviewer"]}

    def finish(state: FlowState) -> dict:
        return {"status": state.get("status") or "complete", "trace": ["finish"]}

    nodes: dict[str, Callable] = {
        "trend-scan": trend_scan,
        "concept-development": concept_development,
        "brand-check": brand_check_node,
        "synthetic-audience-test": synthetic_test,
        "human-approval": human_approval,
        "brief-writer": brief_writer,
        "blocked": blocked,
        "rejected": rejected,
    }
    graph = StateGraph(FlowState)
    graph.add_node("router", router)
    graph.add_node("finish", finish)
    for name, fn in nodes.items():
        graph.add_node(name, fn)
        graph.add_edge(name, "router" if name not in {"blocked", "rejected"} else "finish")
    graph.add_edge(START, "router")
    graph.add_conditional_edges("router", lambda s: s["next_step"], [*nodes, "finish"])
    graph.add_edge("finish", END)
    return graph.compile(checkpointer=checkpointer)


def open_checkpointer(db_path: str | Path | None) -> SqliteSaver:
    path = str(db_path or config.DEFAULT_CHECKPOINT_DB)
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    return SqliteSaver(conn)


ApproveFn = Callable[[dict], bool | dict]


def run_flow(
    trend: str | None = None,
    *,
    auto_approve: bool = False,
    approve_fn: ApproveFn | None = None,
    thread_id: str | None = None,
    db_path: str | Path | None = None,
    notes_dir: str | Path | None = None,
    segment_shares: dict[str, float] | None = None,
    segment_formats: dict[str, list[str]] | None = None,
    model: Model | None = None,
    kb: KnowledgeBase | None = None,
) -> dict:
    """Run the whole flow. Returns the final state plus 'thread_id' and 'model'."""
    model = model or get_model("agent")
    kb = kb or load_knowledge()
    saver = open_checkpointer(db_path)
    app = build_graph(model, kb, saver)
    thread_id = thread_id or uuid.uuid4().hex[:12]
    cfg = {"configurable": {"thread_id": thread_id}, "recursion_limit": 100}
    initial: FlowState = {
        "trend_input": trend,
        "notes_dir": str(notes_dir or config.TREND_NOTES_DIR),
        "segment_shares": segment_shares,
        "segment_formats": segment_formats,
        "concept_revisions": 0,
        "brief_revisions": 0,
        "steps": 0,
        "trace": [],
    }
    result = app.invoke(initial, cfg)
    while "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        if auto_approve:
            decision: bool | dict = {"approved": True, "by": "auto-approve"}
        elif approve_fn is not None:
            decision = approve_fn(payload)
        else:
            decision = {"approved": False, "by": "no approver"}
        result = app.invoke(Command(resume=decision), cfg)
    saver.conn.close()
    final = dict(result)
    final["thread_id"] = thread_id
    final["model"] = model.name
    return final
