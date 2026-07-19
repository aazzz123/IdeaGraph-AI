from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.core.constants import WorkflowStatus


class WorkflowStartResponse(BaseModel):
    run_id: str
    status: WorkflowStatus


class WorkflowRunRead(BaseModel):
    id: str
    project_id: str
    current_step: str
    progress: int
    status: WorkflowStatus
    error: str | None = None
    summary: str | None = None
    created_at: datetime
    updated_at: datetime


class WorkflowEvent(BaseModel):
    run_id: str
    step: str
    step_name: str
    progress: int
    message: str
    payload: dict[str, Any] = Field(default_factory=dict)

