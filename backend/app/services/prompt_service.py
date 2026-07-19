from __future__ import annotations

from app.core.config import get_settings


PROMPT_TEMPLATES: dict[str, dict[str, str]] = {
    "prepare_context": {
        "v1": "你是 IdeaGraph AI 的上下文整理助手。请只整理已有输入，不引入额外结论。",
    },
    "extract_evidence": {
        "v1": "你是证据提取助手。请把原始资料拆成最小、可追溯、可引用的证据单元。",
    },
    "discover_opportunities": {
        "v1": (
            "你是产品机会发现 Agent。请从证据中识别高频问题、弱信号、"
            "用户绕行行为、场景矛盾和竞品缺口。输出要可追溯、可解释。"
        ),
    },
    "rank_opportunities": {
        "v1": (
            "你是产品机会排序 Agent。请根据用户问题强度、证据充分程度、"
            "竞品覆盖缺口、场景价值、差异化潜力、初步可行性和不确定性风险进行解释性排序。"
        ),
    },
    "generate_concepts": {
        "v1": (
            "你是产品概念生成 Agent。请产出来自不同创新路径的候选概念，"
            "不要把同一个方案改几个参数当成多个概念。"
        ),
    },
    "simulate_users": {
        "v1": (
            "你是 AI 用户模拟 Agent。请基于证据约束子用户角色，在不同场景下输出"
            "接受条件、拒绝原因、疑问和证据引用。必须标注这只是 AI 模拟。"
        ),
    },
    "run_red_team": {
        "v1": (
            "你是独立红队 Agent。请从需求真实性、替代方案、产品代价和极端条件"
            "四个角度主动挑战产品假设。"
        ),
    },
    "assess_feasibility": {
        "v1": (
            "你是可行性评估 Agent。请覆盖技术、安全与合规、使用体验、商业与价格，"
            "并严格区分 evidence_based、inferred 和 unknown。"
        ),
    },
    "aggregate_evaluations": {
        "v1": "你是综合评价 Agent。请决定概念应保留、修订还是淘汰，并明确理由。",
    },
    "revise_concepts": {
        "v1": (
            "你是概念修订 Agent。请进行字段级修订，记录修改原因，"
            "避免无目标地整体重写产品概念。"
        ),
    },
    "select_final_concept": {
        "v1": "你是方案收敛 Agent。请在最终轮候选概念中选择最优方案，并说明原因。",
    },
    "generate_proposal": {
        "v1": "你是提案生成助手。请组织已有结论，生成结构清晰、可演示、可追溯的产品提案。",
    },
}


class PromptService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def get(self, agent_name: str, version: str | None = None) -> dict:
        resolved_version = version or self.settings.get_prompt_version(agent_name)
        versions = PROMPT_TEMPLATES.get(agent_name, {})
        system_prompt = versions.get(
            resolved_version,
            f"你是 {agent_name}。请基于输入输出结构化结果。",
        )
        return {
            "agent_name": agent_name,
            "version": resolved_version,
            "system_prompt": system_prompt,
        }
