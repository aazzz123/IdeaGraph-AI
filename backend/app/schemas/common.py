from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class TimestampedModel(BaseModel):
    created_at: datetime | None = None


class MessageResponse(BaseModel):
    message: str


class PaginationMeta(BaseModel):
    total: int = Field(default=0)

