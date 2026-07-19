from __future__ import annotations

import json

from app.core.constants import ConceptStatus
from app.dependencies import llm_client, prompt_service
from app.schemas.llm_outputs import ConceptBatch
from app.workflow.state import ProductWorkflowState


CONCEPT_PATHS = [
    ("一体化", "将电源、接口和线材管理整合为单体产品。"),
    ("模块化", "通过可拆分组件兼顾功率、便携和维护。"),
    ("状态透明", "强调功率分配、温度和设备连接状态可视化。"),
]


def _fallback_concepts(state: ProductWorkflowState) -> list[dict]:
    concepts = []
    for index, opportunity in enumerate(state.get("selected_opportunities", []), start=1):
        path_name, differentiation = CONCEPT_PATHS[(index - 1) % len(CONCEPT_PATHS)]
        concepts.append(
            {
                "source_opportunity_id": opportunity["id"],
                "version": 1,
                "name": f"{path_name}差旅充电方案{index}",
                "target_user": opportunity["target_user"],
                "target_scenario": opportunity["scenario"],
                "positioning": f"面向{opportunity['target_user']}的{path_name}差旅多设备充电产品",
                "core_value": "降低准备步骤，减少线材管理负担，并提升高负载场景下的状态透明度。",
                "product_form": f"{path_name}式桌面/随行充电组合",
                "key_features": ["统一功率分配策略", "高频差旅场景的快速展开与收纳", "关键状态可视化反馈"],
                "differentiation": [differentiation, "区别于单纯参数升级的体验优化路径"],
                "assumptions": ["用户愿意为减少步骤和提升稳定性支付溢价"],
                "risks": ["重量与成本平衡可能成为主要约束"],
                "status": ConceptStatus.ACTIVE.value,
                "round_number": state.get("current_round", 1),
            }
        )
    return concepts[:3]


async def generate_concepts(state: ProductWorkflowState) -> ProductWorkflowState:
    fallback = _fallback_concepts(state)
    prompt = prompt_service.get("generate_concepts")
    try:
        result = await llm_client.generate_structured(
            system_prompt=prompt["system_prompt"],
            user_prompt=json.dumps(
                {
                    "selected_opportunities": state.get("selected_opportunities", []),
                    "requirements": {
                        "count_min": 2,
                        "count_max": 3,
                        "innovation_paths": [item[0] for item in CONCEPT_PATHS],
                    },
                },
                ensure_ascii=False,
            ),
            output_schema=ConceptBatch,
            agent_name="generate_concepts",
            input_summary={
                "selected_opportunity_count": len(state.get("selected_opportunities", [])),
                "project_id": state.get("project_id"),
            },
        )
        concepts = []
        for item in result.items[:3]:
            payload = item.model_dump()
            payload["version"] = 1
            payload["status"] = ConceptStatus.ACTIVE.value
            payload["round_number"] = state.get("current_round", 1)
            concepts.append(payload)
        if not concepts:
            concepts = fallback
    except Exception:
        concepts = fallback
    return {**state, "concepts": concepts}
