from __future__ import annotations

import json

from app.core.constants import DEFAULT_SCENARIOS, DEFAULT_USER_PERSONAS
from app.dependencies import llm_client, prompt_service
from app.schemas.llm_outputs import UserEvaluationBatch
from app.workflow.state import ProductWorkflowState


def _fallback_user_evaluations(state: ProductWorkflowState) -> list[dict]:
    evaluations = []
    evidence_ids = [item["id"] for item in state.get("evidence_units", [])[:5]]
    for concept in state.get("concepts", []):
        for index, role in enumerate(DEFAULT_USER_PERSONAS):
            decision = "有条件接受" if index % 2 == 0 else "接受"
            evaluations.append(
                {
                    "concept_id": concept["id"],
                    "evaluator_name": role,
                    "round_number": state.get("current_round", 1),
                    "score": 4.0 - (index * 0.2),
                    "result": {
                        "role": role,
                        "scenario": DEFAULT_SCENARIOS[index],
                        "decision": decision,
                        "acceptance_reasons": ["减少设备与线材整理负担", "更容易判断当前充电状态"],
                        "rejection_reasons": ["若重量过高会降低携带意愿"] if decision == "有条件接受" else [],
                        "acceptance_condition": "若价格控制在目标区间内且重量可接受，则更容易购买。",
                        "questions": ["满载温升与接口寿命仍需验证"],
                        "evidence_ids": evidence_ids,
                        "simulation_notice": "该结论为AI模拟，不代表真实用户结论。",
                    },
                }
            )
    return evaluations


async def simulate_users(state: ProductWorkflowState) -> ProductWorkflowState:
    fallback = _fallback_user_evaluations(state)
    prompt = prompt_service.get("simulate_users")
    evidence_ids = [item["id"] for item in state.get("evidence_units", [])[:5]]
    evaluations: list[dict] = []
    for concept in state.get("concepts", []):
        try:
            result = await llm_client.generate_structured(
                system_prompt=prompt["system_prompt"],
                user_prompt=json.dumps(
                    {
                        "concept": concept,
                        "personas": DEFAULT_USER_PERSONAS,
                        "scenarios": DEFAULT_SCENARIOS,
                        "evidence_units": state.get("evidence_units", [])[:15],
                    },
                    ensure_ascii=False,
                ),
                output_schema=UserEvaluationBatch,
                agent_name="simulate_users",
                input_summary={
                    "concept_id": concept.get("id"),
                    "project_id": state.get("project_id"),
                },
            )
            concept_items = []
            for index, item in enumerate(result.items[: len(DEFAULT_USER_PERSONAS)]):
                payload = item.model_dump()
                if not payload.get("evidence_ids"):
                    payload["evidence_ids"] = evidence_ids
                concept_items.append(
                    {
                        "concept_id": concept["id"],
                        "evaluator_name": payload["role"],
                        "round_number": state.get("current_round", 1),
                        "score": max(2.5, 4.2 - index * 0.3),
                        "result": payload,
                    }
                )
            evaluations.extend(concept_items or [item for item in fallback if item["concept_id"] == concept["id"]])
        except Exception:
            evaluations.extend([item for item in fallback if item["concept_id"] == concept["id"]])
    return {**state, "user_evaluations": evaluations}
