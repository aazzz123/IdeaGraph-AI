from __future__ import annotations

import json

from app.dependencies import llm_client, prompt_service
from app.schemas.llm_outputs import FinalConceptSelection
from app.workflow.state import ProductWorkflowState


async def select_final_concept(state: ProductWorkflowState) -> ProductWorkflowState:
    concept_scores = state.get("concept_scores", [])
    concepts = {concept["id"]: concept for concept in state.get("concepts", [])}
    fallback_final_concept = concepts.get(concept_scores[0]["concept_id"]) if concept_scores else None
    prompt = prompt_service.get("select_final_concept")
    try:
        result = await llm_client.generate_structured(
            system_prompt=prompt["system_prompt"],
            user_prompt=json.dumps(
                {
                    "concepts": state.get("concepts", []),
                    "concept_scores": concept_scores,
                    "user_evaluations": state.get("user_evaluations", []),
                    "red_team_evaluations": state.get("red_team_evaluations", []),
                    "feasibility_evaluations": state.get("feasibility_evaluations", []),
                },
                ensure_ascii=False,
            ),
            output_schema=FinalConceptSelection,
            agent_name="select_final_concept",
            input_summary={"concept_count": len(concepts), "project_id": state.get("project_id")},
        )
        final_concept = concepts.get(result.selected_concept_id) or fallback_final_concept
        decision = {"selected_concept_id": result.selected_concept_id, "reason": result.reason}
    except Exception:
        final_concept = fallback_final_concept
        decision = {
            "selected_concept_id": final_concept["id"] if final_concept else None,
            "reason": "基于用户接受度、红队风险与可行性综合得分自动选择。",
        }
    return {**state, "final_concept": final_concept, "final_decision": decision}
