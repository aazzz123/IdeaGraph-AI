from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import get_settings
from app.dependencies import (
    evidence_extractor,
    evidence_repository,
    file_parser,
    project_repository,
    source_repository,
    text_cleaner,
    vector_store,
)
from app.schemas.file import FileParseResponse, SourceFileRead

router = APIRouter()


@router.post("/{project_id}/files", response_model=SourceFileRead)
async def upload_file(
    project_id: str,
    file: UploadFile = File(...),
    source_type: str = Form("other"),
) -> SourceFileRead:
    project = project_repository.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    settings = get_settings()
    suffix = Path(file.filename or "upload.bin").suffix.lower().lstrip(".") or "unknown"
    destination = settings.upload_dir / f"{project_id}_{file.filename}"
    destination.write_bytes(await file.read())
    row = source_repository.create(
        project_id=project_id,
        filename=file.filename or destination.name,
        file_type=suffix,
        source_type=source_type,
        file_path=str(destination),
        mime_type=file.content_type,
    )
    return SourceFileRead.model_validate(row)


@router.get("/{project_id}/files", response_model=list[SourceFileRead])
def list_files(project_id: str) -> list[SourceFileRead]:
    return [SourceFileRead.model_validate(item) for item in source_repository.list_by_project(project_id)]


@router.post("/{project_id}/parse", response_model=FileParseResponse)
def parse_project_files(project_id: str) -> FileParseResponse:
    project = project_repository.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    settings = get_settings()
    files = source_repository.list_by_project(project_id)
    total_evidence = 0
    parsed_count = 0
    for source_file in files:
        try:
            raw_text = file_parser.parse(source_file["file_path"], source_file["file_type"])
            cleaned = text_cleaner.clean(raw_text)
            parsed_path = settings.parsed_dir / f"{source_file['id']}.txt"
            parsed_path.write_text(cleaned, encoding="utf-8")
            evidence_items = evidence_extractor.extract(cleaned, source_file["filename"])
            persisted = evidence_repository.create_many(project_id, source_file["id"], evidence_items)
            vector_store.index(project_id, persisted)
            source_repository.update_parse_result(source_file["id"], "completed", str(parsed_path))
            total_evidence += len(persisted)
            parsed_count += 1
        except Exception as exc:
            source_repository.update_parse_result(source_file["id"], "failed", parse_error=str(exc))
    project_repository.update(project_id, payload={"status": "ready"})  # type: ignore[arg-type]
    return FileParseResponse(project_id=project_id, parsed_file_count=parsed_count, evidence_count=total_evidence)

