"""Pydantic output models for every agent."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SYNTHETIC_LABEL = "SYNTHETIC - not real research"


class Citation(BaseModel):
    source: str = Field(description="Path of a knowledge file, relative to the repo root")
    section: str | None = Field(default=None, description="Section or key within the file")


class TrendScores(BaseModel):
    fit: float
    reach: float
    momentum: float
    total: float


class Trend(BaseModel):
    id: str
    title: str
    summary: str
    implication: str
    scores: TrendScores
    citations: list[Citation]


class TrendReport(BaseModel):
    trends: list[Trend]
    selected_trend_id: str


class Concept(BaseModel):
    id: str
    name: str
    route: Literal["functional", "emotional", "cultural"]
    idea: str
    line: str
    visual: str
    proof_point: str = Field(description="id of a proof point in knowledge/brand/world.yaml")
    why_it_fits: str
    citations: list[Citation]


class ConceptSet(BaseModel):
    trend_id: str
    concepts: list[Concept] = Field(min_length=3, max_length=3)


class SegmentScore(BaseModel):
    concept_id: str
    segment_id: str
    score: int = Field(ge=1, le=5)
    reasons: list[str] = Field(min_length=1)


class ConceptAverage(BaseModel):
    concept_id: str
    average: float


class SyntheticTestReport(BaseModel):
    label: str = SYNTHETIC_LABEL
    scores: list[SegmentScore]
    averages: list[ConceptAverage]
    recommended_concept_id: str
    caveats: list[str]
    citations: list[Citation]


class Violation(BaseModel):
    rule: str
    field: str
    found: str
    reason: str


class BrandCheckResult(BaseModel):
    passed: bool
    violations: list[Violation]
    citations: list[Citation]


class CreativeBrief(BaseModel):
    title: str
    background: str
    problem: str
    audience: str
    insight: str
    proposition: str
    reasons_to_believe: list[str]
    tone: str
    mandatories: list[str]
    deliverables: list[str]
    measures: list[str]
    citations: list[Citation]


class MatrixRow(BaseModel):
    segment_id: str
    format: str
    message: str
    cta: str


class ContentMatrix(BaseModel):
    rows: list[MatrixRow]
    citations: list[Citation]


class BriefPackage(BaseModel):
    brief: CreativeBrief
    matrix: ContentMatrix


class RouterDecision(BaseModel):
    skill: str
    reason: str
