from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.core.constants import EvaluationType


DecisionLiteral = Literal["接受", "有条件接受", "拒绝", "无法判断"]


class UserEvaluationResult(BaseModel):
    role: str
    scenario: str
    decision: DecisionLiteral
    acceptance_reasons: list[str] = Field(default_factory=list)
    rejection_reasons: list[str] = Field(default_factory=list)
    acceptance_condition: str | None = None
    questions: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    simulation_notice: str = "该结论为AI模拟，不代表真实用户结论。"


class RedTeamEvaluationResult(BaseModel):
    challenge_type: str
    challenged_assumption: str
    risk_level: Literal["low", "medium", "high"]
    impact: str
    revision_direction: str


class FeasibilityEvaluationResult(BaseModel):
    dimension: str
    status: Literal["evidence_based", "inferred", "unknown"]
    evidence_based: list[str] = Field(default_factory=list)
    inferred: list[str] = Field(default_factory=list)
    unknown: list[str] = Field(default_factory=list)
    recommendation: str


class EvaluationRead(BaseModel):
    id: str
    project_id: str
    concept_id: str
    evaluator_type: EvaluationType
    evaluator_name: str
    round_number: int
    result: dict
    score: float | None = None
    created_at: datetime


class EvaluationListResponse(BaseModel):
    items: list[EvaluationRead]
    total: int

