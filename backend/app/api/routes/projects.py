from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.dependencies import project_repository
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate

router = APIRouter()


@router.post("", response_model=ProjectRead)
def create_project(payload: ProjectCreate) -> ProjectRead:
    return ProjectRead.model_validate(project_repository.create(payload))


@router.get("", response_model=list[ProjectRead])
def list_projects() -> list[ProjectRead]:
    return [ProjectRead.model_validate(item) for item in project_repository.list()]


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: str) -> ProjectRead:
    project = project_repository.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectRead.model_validate(project)


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(project_id: str, payload: ProjectUpdate) -> ProjectRead:
    project = project_repository.update(project_id, payload)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectRead.model_validate(project)

