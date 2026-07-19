from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


EvidenceType = Literal[
    "complaint",
    "need",
    "workaround",
    "product_parameter",
    "technical_constraint",
    "market_signal",
]

QualityLevel = Literal["high", "medium", "low"]


class EvidenceUnit(BaseModel):
    id: str
    original_text: str
    summary: str
    evidence_type: EvidenceType
    user_type: str | None = None
    scenario: str | None = None
    product_name: str | None = None
    quality_level: QualityLevel
    source_location: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime | None = None


class EvidenceListResponse(BaseModel):
    items: list[EvidenceUnit]
    total: int

