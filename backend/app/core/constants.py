from enum import Enum


class ProjectStatus(str, Enum):
    DRAFT = "draft"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class FileType(str, Enum):
    CSV = "csv"
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    UNKNOWN = "unknown"


class SourceType(str, Enum):
    COMPETITOR = "competitor"
    REVIEW = "review"
    RESEARCH = "research"
    TECHNICAL = "technical"
    OTHER = "other"


class ParseStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ConceptStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    REVISED = "revised"
    REJECTED = "rejected"
    FINAL = "final"


class EvaluationType(str, Enum):
    USER = "user"
    RED_TEAM = "red_team"
    FEASIBILITY = "feasibility"


AGENT_NAMES = {
    "prepare_context": "prepare_context",
    "extract_evidence": "extract_evidence",
    "discover_opportunities": "discover_opportunities",
    "rank_opportunities": "rank_opportunities",
    "generate_concepts": "generate_concepts",
    "simulate_users": "simulate_users",
    "run_red_team": "run_red_team",
    "assess_feasibility": "assess_feasibility",
    "aggregate_evaluations": "aggregate_evaluations",
    "revise_concepts": "revise_concepts",
    "select_final_concept": "select_final_concept",
    "generate_proposal": "generate_proposal",
}

WORKFLOW_STEPS = [
    ("prepare_context", "任务上下文准备"),
    ("extract_evidence", "证据提取"),
    ("discover_opportunities", "产品机会发现"),
    ("rank_opportunities", "机会筛选"),
    ("generate_concepts", "概念生成"),
    ("simulate_users", "AI用户模拟"),
    ("run_red_team", "红队挑战"),
    ("assess_feasibility", "可行性评估"),
    ("aggregate_evaluations", "综合评价"),
    ("revise_concepts", "自动修订"),
    ("select_final_concept", "方案收敛"),
    ("generate_proposal", "提案生成"),
]

DEFAULT_USER_PERSONAS = [
    "高频商务差旅用户",
    "多设备移动办公用户",
    "价格敏感型轻差旅用户",
    "安全稳定敏感用户",
]

DEFAULT_SCENARIOS = [
    "酒店夜间多设备充电",
    "机场临时补电",
    "咖啡店单插座办公",
    "夜间长时间满载充电",
]
