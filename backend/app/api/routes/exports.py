from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.config import get_settings
from app.dependencies import docx_exporter, project_repository, proposal_repository
from app.schemas.proposal import ExportRead

router = APIRouter()


@router.post("/projects/{project_id}/exports/docx", response_model=ExportRead)
def export_docx(project_id: str) -> ExportRead:
    if not project_repository.get(project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    proposal = proposal_repository.get_by_project(project_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    settings = get_settings()
    output_path = settings.export_dir / f"{project_id}_proposal.docx"
    file_path = docx_exporter.export(proposal["content"], str(output_path))
    proposal = proposal_repository.upsert(project_id, proposal.get("final_concept_id"), proposal["content"], file_path)
    export_row = proposal_repository.create_export(project_id, proposal["id"], file_path)
    export_row["download_url"] = f"{get_settings().api_v1_prefix}/exports/{export_row['id']}/download"
    return ExportRead.model_validate(export_row)


@router.get("/exports/{export_id}/download")
def download_export(export_id: str) -> FileResponse:
    export = proposal_repository.get_export(export_id)
    if not export:
        raise HTTPException(status_code=404, detail="Export not found")
    path = Path(export["file_path"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="Export file missing")
    return FileResponse(path=path, filename=path.name, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

