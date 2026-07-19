from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.core.constants import ConceptStatus


class ProductConcept(BaseModel):
    id: str | None = None
    name: str
    source_opportunity_id: str
    target_user: str
    target_scenario: str
    positioning: str
    core_value: str
    product_form: str
    key_features: list[str]
    differentiation: list[str]
    assumptions: list[str]
    risks: list[str]
    version: int = 1
    status: ConceptStatus = ConceptStatus.DRAFT
    revision_reason: str | None = None
    round_number: int = 1
    created_at: datetime | None = None


class ConceptListResponse(BaseModel):
    items: list[ProductConcept]
    total: int

