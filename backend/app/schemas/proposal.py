from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ProposalRead(BaseModel):
    id: str
    project_id: str
    final_concept_id: str | None = None
    content: dict[str, Any] = Field(default_factory=dict)
    version: int
    docx_path: str | None = None
    created_at: datetime
    updated_at: datetime


class ExportRead(BaseModel):
    id: str
    project_id: str
    proposal_id: str
    file_path: str
    download_url: str
    created_at: datetime

