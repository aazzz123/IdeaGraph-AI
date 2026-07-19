from __future__ import annotations

from app.workflow.state import ProductWorkflowState


def route_after_evaluation(state: ProductWorkflowState) -> str:
    current_round = state.get("current_round", 1)
    concepts_to_revise = state.get("concepts_to_revise", [])
    if concepts_to_revise and current_round < 2:
        return "revise"
    return "select_final"

