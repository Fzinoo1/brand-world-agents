"""Judge: scores a run 1 to 5 on the four rubric criteria.

Offline (default) the judge is a stub that maps the automated scores to 1-5. It is labelled
judge_model=stub so nobody mistakes it for an independent opinion. With ANTHROPIC_API_KEY set
and --judge passed, claude-haiku-5-5 reads the rubric and the outputs and scores them."""

from __future__ import annotations

import json

from pydantic import BaseModel, Field

from .. import config
from ..llm import Model, StubModel, get_model
from .checks import CRITERIA, released


class JudgeVerdict(BaseModel):
    on_brand: int = Field(ge=1, le=5)
    grounded: int = Field(ge=1, le=5)
    useful: int = Field(ge=1, le=5)
    distinct: int = Field(ge=1, le=5)
    reasons: str


def to_five(score: float) -> int:
    return int(min(5, max(1, round(1 + 4 * score))))


def judge_input(state: dict) -> dict:
    """Everything the judge sees: released concepts and brief, plus the synthetic test."""
    out = dict(released(state))
    if state.get("test_report"):
        out["synthetic_test_report"] = state["test_report"]
    out["status"] = state.get("status")
    return out


def judge_case(state: dict, auto_scores: dict, model: Model) -> JudgeVerdict:
    rubric = (config.EVAL_DIR / "rubric.md").read_text(encoding="utf-8")
    outputs = json.dumps(judge_input(state), indent=1)[:80000]
    prompt = (
        "You are judging the output of a brand strategy agent system for a fictional brand. "
        "Score each criterion from 1 to 5 using the rubric. Be strict and brief in your reasons. "
        "The synthetic test report is included so you see the full output; it is labelled "
        "synthetic and is not research, so judge it as such.\n\n"
        f"RUBRIC:\n{rubric}\n\nOUTPUTS:\n{outputs}"
    )

    def stub() -> JudgeVerdict:
        mapped = {c: to_five(auto_scores[c]) for c in CRITERIA}
        return JudgeVerdict(**mapped, reasons="Stub judge: automated scores mapped to 1-5.")

    return model.structured("judge", prompt, JudgeVerdict, stub)


def get_judge(use_llm: bool) -> Model:
    return get_model("judge") if use_llm else StubModel()
