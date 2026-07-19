from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env", override=False)


def _read_str(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _read_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    return int(raw) if raw not in (None, "") else default


def _read_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    return float(raw) if raw not in (None, "") else default


def _agent_env_name(agent_name: str) -> str:
    return agent_name.upper().replace("-", "_")


@dataclass(slots=True)
class AgentModelConfig:
    provider: str
    model: str
    api_key: str
    base_url: str
    timeout_seconds: int
    max_retries: int
    temperature: float
    max_tokens: int
    enabled: bool = True


@dataclass(slots=True)
class Settings:
    app_name: str = _read_str("APP_NAME", "IdeaGraph AI Backend")
    api_v1_prefix: str = _read_str("API_V1_PREFIX", "/api/v1")
    database_url: str = _read_str("DATABASE_URL", "storage/ideagraph.db")
    storage_root: Path = Path(_read_str("STORAGE_ROOT", "storage"))
    upload_dir: Path = Path(_read_str("UPLOAD_DIR", "storage/uploads"))
    parsed_dir: Path = Path(_read_str("PARSED_DIR", "storage/parsed"))
    export_dir: Path = Path(_read_str("EXPORT_DIR", "storage/exports"))
    vector_store_dir: Path = Path(_read_str("VECTOR_STORE_DIR", "storage/vector_store"))
    allowed_origins: list[str] = field(
        default_factory=lambda: [
            origin.strip()
            for origin in _read_str("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
            if origin.strip()
        ]
    )
    max_workflow_rounds: int = _read_int("MAX_WORKFLOW_ROUNDS", 2)
    top_opportunity_count: int = _read_int("TOP_OPPORTUNITY_COUNT", 3)
    max_concept_count: int = _read_int("MAX_CONCEPT_COUNT", 3)

    llm_mode: str = _read_str("LLM_MODE", "mock")
    llm_provider: str = _read_str("LLM_PROVIDER", "openai_compatible")
    llm_model: str = _read_str("LLM_MODEL", "gpt-4.1-mini")
    llm_api_key: str = _read_str("LLM_API_KEY", "")
    llm_base_url: str = _read_str("LLM_BASE_URL", "https://api.openai.com/v1")
    llm_timeout_seconds: int = _read_int("LLM_TIMEOUT_SECONDS", 90)
    llm_max_retries: int = _read_int("LLM_MAX_RETRIES", 2)
    llm_temperature: float = _read_float("LLM_TEMPERATURE", 0.3)
    llm_max_tokens: int = _read_int("LLM_MAX_TOKENS", 4000)
    llm_structured_output_strategy: str = _read_str("LLM_STRUCTURED_OUTPUT_STRATEGY", "auto")

    def ensure_directories(self) -> None:
        for path in [
            self.storage_root,
            self.upload_dir,
            self.parsed_dir,
            self.export_dir,
            self.vector_store_dir,
        ]:
            path.mkdir(parents=True, exist_ok=True)

    @property
    def database_path(self) -> Path:
        return Path(self.database_url)

    def get_prompt_version(self, agent_name: str) -> str:
        env_name = f"PROMPT_VERSION_{_agent_env_name(agent_name)}"
        return _read_str(env_name, "v1")

    def get_agent_model_config(self, agent_name: str) -> AgentModelConfig:
        suffix = _agent_env_name(agent_name)
        enabled_raw = _read_str(f"{suffix}_ENABLED", "true").lower()
        enabled = enabled_raw not in {"0", "false", "no"}
        return AgentModelConfig(
            provider=_read_str(f"{suffix}_LLM_PROVIDER", self.llm_provider),
            model=_read_str(f"{suffix}_LLM_MODEL", self.llm_model),
            api_key=_read_str(f"{suffix}_LLM_API_KEY", self.llm_api_key),
            base_url=_read_str(f"{suffix}_LLM_BASE_URL", self.llm_base_url),
            timeout_seconds=_read_int(f"{suffix}_LLM_TIMEOUT_SECONDS", self.llm_timeout_seconds),
            max_retries=_read_int(f"{suffix}_LLM_MAX_RETRIES", self.llm_max_retries),
            temperature=_read_float(f"{suffix}_LLM_TEMPERATURE", self.llm_temperature),
            max_tokens=_read_int(f"{suffix}_LLM_MAX_TOKENS", self.llm_max_tokens),
            enabled=enabled,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
