from __future__ import annotations

import json

from app.dependencies import llm_client, prompt_service
from app.schemas.llm_outputs import FeasibilityEvaluationBatch
from app.workflow.state import ProductWorkflowState


DIMENSIONS = ["技术合理性", "安全与合规", "使用体验", "商业与价格"]


def _fallback_feasibility(state: ProductWorkflowState) -> list[dict]:
    evaluations = []
    for concept in state.get("concepts", []):
        for dimension in DIMENSIONS:
            status = "unknown" if dimension == "安全与合规" else "inferred"
            evaluations.append(
                {
                    "concept_id": concept["id"],
                    "evaluator_name": dimension,
                    "round_number": state.get("current_round", 1),
                    "score": 3.8 if status != "unknown" else 2.8,
                    "result": {
                        "dimension": dimension,
                        "status": status,
                        "evidence_based": ["现有资料可支持差旅多设备场景存在真实需求"] if status == "evidence_based" else [],
                        "inferred": ["整合式设计有望减少操作步骤"] if status == "inferred" else [],
                        "unknown": ["温升、安全认证和长期耐用性需要真实专家确认"] if status == "unknown" else [],
                        "recommendation": "保留方案，但将高风险未知项转入验证计划。",
                    },
                }
            )
    return evaluations


async def assess_feasibility(state: ProductWorkflowState) -> ProductWorkflowState:
    fallback = _fallback_feasibility(state)
    prompt = prompt_service.get("assess_feasibility")
    evaluations: list[dict] = []
    for concept in state.get("concepts", []):
        try:
            result = await llm_client.generate_structured(
                system_prompt=prompt["system_prompt"],
                user_prompt=json.dumps(
                    {
                        "concept": concept,
                        "dimensions": DIMENSIONS,
                        "red_team_evaluations": [item for item in state.get("red_team_evaluations", []) if item["concept_id"] == concept["id"]],
                        "evidence_units": state.get("evidence_units", [])[:20],
                    },
                    ensure_ascii=False,
                ),
                output_schema=FeasibilityEvaluationBatch,
                agent_name="assess_feasibility",
                input_summary={"concept_id": concept.get("id"), "project_id": state.get("project_id")},
            )
            concept_items = []
            for item in result.items[: len(DIMENSIONS)]:
                payload = item.model_dump()
                score = 3.8 if payload["status"] != "unknown" else 2.8
                concept_items.append(
                    {
                        "concept_id": concept["id"],
                        "evaluator_name": payload["dimension"],
                        "round_number": state.get("current_round", 1),
                        "score": score,
                        "result": payload,
                    }
                )
            evaluations.extend(concept_items or [item for item in fallback if item["concept_id"] == concept["id"]])
        except Exception:
            evaluations.extend([item for item in fallback if item["concept_id"] == concept["id"]])
    return {**state, "feasibility_evaluations": evaluations}
