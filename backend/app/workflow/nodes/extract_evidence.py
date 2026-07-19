from __future__ import annotations

from app.dependencies import evidence_repository, source_repository
from app.workflow.state import ProductWorkflowState


async def extract_evidence(state: ProductWorkflowState) -> ProductWorkflowState:
    evidence = evidence_repository.list_by_project(state["project_id"])
    files = source_repository.list_by_project(state["project_id"])
    return {
        **state,
        "files": files,
        "evidence_units": evidence,
    }

