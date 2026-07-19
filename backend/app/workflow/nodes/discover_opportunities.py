from __future__ import annotations

import json
from collections import defaultdict

from app.dependencies import llm_client, prompt_service, scoring_service
from app.schemas.llm_outputs import OpportunityBatch
from app.workflow.state import ProductWorkflowState


def _fallback_opportunities(state: ProductWorkflowState) -> list[dict]:
    evidence_units = state.get("evidence_units", [])
    grouped: dict[str, list[dict]] = defaultdict(list)
    for evidence in evidence_units:
        key = evidence.get("evidence_type", "market_signal")
        grouped[key].append(evidence)

    opportunities = []
    for index, (group_key, items) in enumerate(grouped.items(), start=1):
        first = items[0]
        problem_strength = min(5, max(2, len(items)))
        risk_penalty = 1 if group_key == "technical_constraint" else 0
        score_detail = scoring_service.score_opportunity(len(items), problem_strength, risk_penalty)
        opportunities.append(
            {
                "title": f"{group_key}驱动的机会{index}",
                "target_user": state["project_context"]["target_users"][0]
                if state["project_context"]["target_users"]
                else "目标用户",
                "scenario": state["project_context"]["scenario"],
                "user_job": "在差旅途中稳定管理多设备充电",
                "current_problem": first["summary"],
                "existing_solution_gap": "现有产品通常只解决部分接口或功率问题，未降低整体操作复杂度。",
                "potential_value": "通过减少步骤、提升状态透明度和功率管理效率改善差旅充电体验。",
                "supporting_evidence_ids": [item["id"] for item in items[:5]],
                "uncertainty_items": ["真实购买决策权重仍需后续验证"],
                "score_detail": score_detail,
                "rank_order": index,
                "selected": False,
            }
        )
    return opportunities[:8]


async def discover_opportunities(state: ProductWorkflowState) -> ProductWorkflowState:
    fallback = _fallback_opportunities(state)
    prompt = prompt_service.get("discover_opportunities")
    try:
        evidence_subset = state.get("evidence_units", [])[:25]
        result = await llm_client.generate_structured(
            system_prompt=prompt["system_prompt"],
            user_prompt=json.dumps(
                {
                    "project_context": state.get("project_context", {}),
                    "evidence_units": evidence_subset,
                    "requirements": {
                        "count_min": 5,
                        "count_max": 8,
                        "focus": ["高频问题", "弱信号", "绕行行为", "竞品缺口"],
                    },
                },
                ensure_ascii=False,
            ),
            output_schema=OpportunityBatch,
            agent_name="discover_opportunities",
            input_summary={
                "evidence_count": len(state.get("evidence_units", [])),
                "project_id": state.get("project_id"),
            },
        )
        opportunities = []
        for index, item in enumerate(result.items[:8], start=1):
            payload = item.model_dump()
            if not payload.get("supporting_evidence_ids"):
                payload["supporting_evidence_ids"] = [ev["id"] for ev in evidence_subset[:5]]
            if not payload.get("score_detail"):
                payload["score_detail"] = fallback[min(index - 1, len(fallback) - 1)]["score_detail"] if fallback else {}
            payload["rank_order"] = index
            payload["selected"] = False
            opportunities.append(payload)
        if not opportunities:
            opportunities = fallback
    except Exception:
        opportunities = fallback
    return {**state, "opportunities": opportunities}
