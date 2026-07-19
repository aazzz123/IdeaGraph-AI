from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.core.constants import FileType, ParseStatus, SourceType


class SourceFileRead(BaseModel):
    id: str
    project_id: str
    filename: str
    file_type: FileType
    source_type: SourceType
    file_path: str
    mime_type: str | None = None
    parse_status: ParseStatus
    parse_error: str | None = None
    parsed_text_path: str | None = None
    created_at: datetime


class FileParseResponse(BaseModel):
    project_id: str
    parsed_file_count: int
    evidence_count: int

