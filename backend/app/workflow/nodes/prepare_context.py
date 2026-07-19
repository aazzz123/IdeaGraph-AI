from __future__ import annotations

from app.dependencies import project_repository, source_repository
from app.workflow.state import ProductWorkflowState


async def prepare_context(state: ProductWorkflowState) -> ProductWorkflowState:
    project = project_repository.get(state["project_id"])
    files = source_repository.list_by_project(state["project_id"])
    return {
        **state,
        "project_context": project,
        "files": files,
    }

