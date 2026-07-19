from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ProductOpportunity(BaseModel):
    id: str | None = None
    title: str
    target_user: str
    scenario: str
    user_job: str
    current_problem: str
    existing_solution_gap: str
    potential_value: str
    supporting_evidence_ids: list[str]
    uncertainty_items: list[str]
    score_detail: dict[str, float] = Field(default_factory=dict)
    rank_order: int = 0
    selected: bool = False
    created_at: datetime | None = None


class OpportunityListResponse(BaseModel):
    items: list[ProductOpportunity]
    total: int

