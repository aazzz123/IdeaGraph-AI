from __future__ import annotations

import json

from app.dependencies import llm_client, prompt_service
from app.schemas.llm_outputs import RedTeamEvaluationBatch
from app.workflow.state import ProductWorkflowState


CHALLENGES = [
    ("需求真实性", "用户是否真的会为减少一步收纳操作买单"),
    ("替代方案", "现有 GaN 充电头加理线方案是否已经足够"),
    ("产品代价", "整合设计是否带来额外重量、成本和故障点"),
    ("极端条件", "老旧插座、高温、满载下是否仍可靠"),
]


def _fallback_red_team(state: ProductWorkflowState) -> list[dict]:
    evaluations = []
    for concept in state.get("concepts", []):
        for name, assumption in CHALLENGES:
            risk_level = "medium" if name != "极端条件" else "high"
            evaluations.append(
                {
                    "concept_id": concept["id"],
                    "evaluator_name": name,
                    "round_number": state.get("current_round", 1),
                    "score": 2.0 if risk_level == "high" else 3.0,
                    "result": {
                        "challenge_type": name,
                        "challenged_assumption": assumption,
                        "risk_level": risk_level,
                        "impact": "若不解决将削弱购买理由或提升售后风险。",
                        "revision_direction": "收敛功能范围、降低重量并强化异常状态提示。",
                    },
                }
            )
    return evaluations


async def run_red_team(state: ProductWorkflowState) -> ProductWorkflowState:
    fallback = _fallback_red_team(state)
    prompt = prompt_service.get("run_red_team")
    evaluations: list[dict] = []
    for concept in state.get("concepts", []):
        try:
            result = await llm_client.generate_structured(
                system_prompt=prompt["system_prompt"],
                user_prompt=json.dumps(
                    {
                        "concept": concept,
                        "challenge_views": CHALLENGES,
                        "user_evaluations": [item for item in state.get("user_evaluations", []) if item["concept_id"] == concept["id"]],
                    },
                    ensure_ascii=False,
                ),
                output_schema=RedTeamEvaluationBatch,
                agent_name="run_red_team",
                input_summary={"concept_id": concept.get("id"), "project_id": state.get("project_id")},
            )
            concept_items = []
            for item in result.items[: len(CHALLENGES)]:
                payload = item.model_dump()
                concept_items.append(
                    {
                        "concept_id": concept["id"],
                        "evaluator_name": payload["challenge_type"],
                        "round_number": state.get("current_round", 1),
                        "score": 2.0 if payload["risk_level"] == "high" else 3.0,
                        "result": payload,
                    }
                )
            evaluations.extend(concept_items or [item for item in fallback if item["concept_id"] == concept["id"]])
        except Exception:
            evaluations.extend([item for item in fallback if item["concept_id"] == concept["id"]])
    return {**state, "red_team_evaluations": evaluations}
