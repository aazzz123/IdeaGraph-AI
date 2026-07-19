from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.concept import ProductConcept
from app.schemas.evaluation import (
    FeasibilityEvaluationResult,
    RedTeamEvaluationResult,
    UserEvaluationResult,
)
from app.schemas.opportunity import ProductOpportunity


class OpportunityBatch(BaseModel):
    items: list[ProductOpportunity] = Field(default_factory=list)


class ConceptBatch(BaseModel):
    items: list[ProductConcept] = Field(default_factory=list)


class UserEvaluationBatch(BaseModel):
    items: list[UserEvaluationResult] = Field(default_factory=list)


class RedTeamEvaluationBatch(BaseModel):
    items: list[RedTeamEvaluationResult] = Field(default_factory=list)


class FeasibilityEvaluationBatch(BaseModel):
    items: list[FeasibilityEvaluationResult] = Field(default_factory=list)


class RevisedConceptItem(BaseModel):
    source_concept_id: str
    name: str
    target_user: str
    target_scenario: str
    positioning: str
    core_value: str
    product_form: str
    key_features: list[str] = Field(default_factory=list)
    differentiation: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    revision_reason: str


class RevisedConceptBatch(BaseModel):
    items: list[RevisedConceptItem] = Field(default_factory=list)


class FinalConceptSelection(BaseModel):
    selected_concept_id: str | None = None
    reason: str


class ProposalNarrative(BaseModel):
    background_summary: str
    target_user_summary: str
    insight_summary: str
    final_concept_summary: str
    feasibility_summary: str
    risk_validation_plan: str
    decision_rationale: str
