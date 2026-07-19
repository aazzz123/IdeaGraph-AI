from __future__ import annotations

import json

from app.core.constants import ConceptStatus
from app.dependencies import llm_client, prompt_service
from app.schemas.llm_outputs import RevisedConceptBatch
from app.utils import new_id
from app.workflow.state import ProductWorkflowState


def _fallback_revisions(state: ProductWorkflowState) -> list[dict]:
    current_round = state.get("current_round", 1)
    revised = []
    for concept in state.get("concepts", []):
        new_concept = dict(concept)
        if concept["id"] in state.get("concepts_to_revise", []):
            new_concept["id"] = new_id("cpt")
            new_concept["version"] = concept["version"] + 1
            new_concept["round_number"] = current_round + 1
            new_concept["status"] = ConceptStatus.REVISED.value
            new_concept["revision_reason"] = "根据用户接受条件、红队风险和可行性未知项收敛功能范围。"
            new_concept["key_features"] = concept["key_features"] + ["强化异常状态提示", "控制重量与收纳复杂度"]
            new_concept["risks"] = ["仍需验证高温满载场景安全性"]
        revised.append(new_concept)
    return revised


async def revise_concepts(state: ProductWorkflowState) -> ProductWorkflowState:
    fallback = _fallback_revisions(state)
    prompt = prompt_service.get("revise_concepts")
    current_round = state.get("current_round", 1)
    revised: list[dict] = []
    try:
        result = await llm_client.generate_structured(
            system_prompt=prompt["system_prompt"],
            user_prompt=json.dumps(
                {
                    "concepts_to_revise": [item for item in state.get("concepts", []) if item["id"] in state.get("concepts_to_revise", [])],
                    "user_evaluations": state.get("user_evaluations", []),
                    "red_team_evaluations": state.get("red_team_evaluations", []),
                    "feasibility_evaluations": state.get("feasibility_evaluations", []),
                    "instruction": "仅输出需要修订的概念新版本，保持 source_concept_id 与原概念对应。",
                },
                ensure_ascii=False,
            ),
            output_schema=RevisedConceptBatch,
            agent_name="revise_concepts",
            input_summary={
                "revise_count": len(state.get("concepts_to_revise", [])),
                "project_id": state.get("project_id"),
            },
        )
        revised_map = {item.source_concept_id: item.model_dump() for item in result.items}
        for concept in state.get("concepts", []):
            if concept["id"] not in revised_map:
                revised.append(dict(concept))
                continue
            update = revised_map[concept["id"]]
            revised.append(
                {
                    **concept,
                    "id": new_id("cpt"),
                    "version": concept["version"] + 1,
                    "round_number": current_round + 1,
                    "status": ConceptStatus.REVISED.value,
                    "name": update["name"],
                    "target_user": update["target_user"],
                    "target_scenario": update["target_scenario"],
                    "positioning": update["positioning"],
                    "core_value": update["core_value"],
                    "product_form": update["product_form"],
                    "key_features": update["key_features"],
                    "differentiation": update["differentiation"],
                    "assumptions": update["assumptions"],
                    "risks": update["risks"],
                    "revision_reason": update["revision_reason"],
                }
            )
        if not revised:
            revised = fallback
    except Exception:
        revised = fallback
    return {**state, "concepts": revised, "current_round": current_round + 1}
