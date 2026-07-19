from __future__ import annotations

from app.core.config import get_settings
from app.workflow.state import ProductWorkflowState


async def rank_opportunities(state: ProductWorkflowState) -> ProductWorkflowState:
    opportunities = sorted(
        state.get("opportunities", []),
        key=lambda item: item["score_detail"].get("total", 0),
        reverse=True,
    )
    top_n = get_settings().top_opportunity_count
    selected = []
    for index, opportunity in enumerate(opportunities, start=1):
        opportunity["rank_order"] = index
        opportunity["selected"] = index <= top_n
        if opportunity["selected"]:
            selected.append(opportunity)
    return {**state, "opportunities": opportunities, "selected_opportunities": selected}

