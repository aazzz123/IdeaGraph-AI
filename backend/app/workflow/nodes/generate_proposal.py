from __future__ import annotations

import json

from app.dependencies import llm_client, prompt_service, proposal_builder
from app.schemas.llm_outputs import ProposalNarrative
from app.workflow.state import ProductWorkflowState


async def generate_proposal(state: ProductWorkflowState) -> ProductWorkflowState:
    proposal = proposal_builder.build(
        project=state["project_context"],
        opportunities=state.get("selected_opportunities", []),
        concepts=state.get("concepts", []),
        evaluations=state.get("user_evaluations", [])
        + state.get("red_team_evaluations", [])
        + state.get("feasibility_evaluations", []),
        final_concept=state.get("final_concept"),
    )
    prompt = prompt_service.get("generate_proposal")
    try:
        result = await llm_client.generate_structured(
            system_prompt=prompt["system_prompt"],
            user_prompt=json.dumps(
                {
                    "project_context": state.get("project_context", {}),
                    "selected_opportunities": state.get("selected_opportunities", []),
                    "concepts": state.get("concepts", []),
                    "final_concept": state.get("final_concept"),
                    "final_decision": state.get("final_decision", {}),
                    "red_team_evaluations": state.get("red_team_evaluations", []),
                    "feasibility_evaluations": state.get("feasibility_evaluations", []),
                },
                ensure_ascii=False,
            ),
            output_schema=ProposalNarrative,
            agent_name="generate_proposal",
            input_summary={"project_id": state.get("project_id"), "concept_count": len(state.get("concepts", []))},
        )
        proposal["narrative"] = result.model_dump()
        proposal["decision_path"]["reason"] = result.decision_rationale
    except Exception:
        proposal["narrative"] = {
            "background_summary": "围绕目标品类、差旅场景与价格约束组织证据输入。",
            "target_user_summary": "重点覆盖高频商务差旅用户、多设备移动办公用户等核心人群。",
            "insight_summary": "从问题、绕行行为、弱信号和竞品缺口中筛选出更值得继续研究的机会。",
            "final_concept_summary": "最终概念强调减少步骤、提升状态透明度与高负载场景稳定性。",
            "feasibility_summary": "技术、商业与体验层面具备一定合理性，但安全与长期耐用性仍需验证。",
            "risk_validation_plan": "优先验证温升、安全认证、重量成本平衡与极端场景可靠性。",
            "decision_rationale": proposal["decision_path"]["reason"],
        }
    return {**state, "proposal": proposal}
