from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.core.constants import ProjectStatus


class ProjectCreate(BaseModel):
    name: str
    category: str
    scenario: str
    target_market: str
    target_users: list[str]
    price_min: float | None = None
    price_max: float | None = None
    exploration_goal: str
    constraints: list[str] = Field(default_factory=list)


class ProjectUpdate(BaseModel):
    name: str | None = None
    scenario: str | None = None
    target_users: list[str] | None = None
    exploration_goal: str | None = None
    constraints: list[str] | None = None
    status: ProjectStatus | None = None


class ProjectRead(ProjectCreate):
    id: str
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

