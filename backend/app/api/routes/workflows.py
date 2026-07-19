from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.dependencies import project_repository, workflow_event_service, workflow_repository
from app.schemas.workflow import WorkflowRunRead, WorkflowStartResponse
from app.workflow.graph import ProductWorkflow

router = APIRouter()
workflow = ProductWorkflow()


@router.post("/projects/{project_id}/workflow/start", response_model=WorkflowStartResponse)
async def start_workflow(project_id: str) -> WorkflowStartResponse:
    project = project_repository.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    run = workflow_repository.create(project_id)
    asyncio.create_task(workflow.run(project_id, run["id"]))
    return WorkflowStartResponse(run_id=run["id"], status=run["status"])


@router.get("/workflow-runs/{run_id}", response_model=WorkflowRunRead)
def get_workflow_run(run_id: str) -> WorkflowRunRead:
    run = workflow_repository.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    return WorkflowRunRead.model_validate(run)


@router.get("/workflow-runs/{run_id}/events")
async def stream_workflow_events(run_id: str) -> StreamingResponse:
    if not workflow_repository.get(run_id):
        raise HTTPException(status_code=404, detail="Workflow run not found")
    return StreamingResponse(workflow_event_service.stream(run_id), media_type="text/event-stream")

