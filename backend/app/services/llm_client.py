from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import asdict
from time import perf_counter
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pydantic import BaseModel

from app.core.config import AgentModelConfig, get_settings

logger = logging.getLogger(__name__)


class LLMClientError(RuntimeError):
    pass


class LLMClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: type[BaseModel],
        *,
        agent_name: str = "default",
        input_summary: dict[str, Any] | None = None,
    ) -> BaseModel:
        config = self.settings.get_agent_model_config(agent_name)
        if self.settings.llm_mode == "mock" or not config.enabled:
            logger.info(
                "LLM mock mode active | agent=%s | model=%s | provider=%s",
                agent_name,
                config.model,
                config.provider,
                extra={"agent_name": agent_name, "model_config": asdict(config)},
            )
            return output_schema.model_validate({})

        if config.provider not in {"openai_compatible", "oneapi"}:
            raise LLMClientError(f"Unsupported LLM provider: {config.provider}")

        if not config.api_key:
            raise LLMClientError(
                f"LLM_API_KEY is required when LLM_MODE={self.settings.llm_mode} for agent {agent_name}"
            )

        started_at = perf_counter()
        last_error: Exception | None = None
        for attempt in range(config.max_retries + 1):
            try:
                result = await asyncio.to_thread(
                    self._call_provider,
                    config,
                    system_prompt,
                    user_prompt,
                    output_schema,
                )
                latency = perf_counter() - started_at
                logger.info(
                    (
                        "LLM structured generation succeeded | "
                        "agent=%s | model=%s | provider=%s | attempt=%s | latency_seconds=%s"
                    ),
                    agent_name,
                    config.model,
                    config.provider,
                    attempt,
                    round(latency, 3),
                    extra={
                        "agent_name": agent_name,
                        "model_name": config.model,
                        "prompt_version": self.settings.get_prompt_version(agent_name),
                        "input_summary": input_summary or {},
                        "latency_seconds": round(latency, 3),
                        "retry_count": attempt,
                    },
                )
                return result
            except Exception as exc:
                last_error = exc
                logger.warning(
                    (
                        "LLM structured generation failed | "
                        "agent=%s | model=%s | provider=%s | attempt=%s | error=%s"
                    ),
                    agent_name,
                    config.model,
                    config.provider,
                    attempt,
                    str(exc),
                    extra={
                        "agent_name": agent_name,
                        "model_name": config.model,
                        "retry_count": attempt,
                        "error": str(exc),
                    },
                )
                if attempt >= config.max_retries:
                    break
                await asyncio.sleep(min(1.5 * (attempt + 1), 4))

        raise LLMClientError(
            f"Structured generation failed for agent {agent_name}: {last_error}"
        ) from last_error

    def _call_provider(
        self,
        config: AgentModelConfig,
        system_prompt: str,
        user_prompt: str,
        output_schema: type[BaseModel],
    ) -> BaseModel:
        strategy = self.settings.llm_structured_output_strategy.lower()
        if config.provider == "oneapi":
            strategy = "prompt_json" if strategy == "auto" else strategy
        else:
            strategy = "json_schema" if strategy == "auto" else strategy

        if strategy == "json_schema":
            try:
                return self._call_openai_compatible(
                    config,
                    system_prompt,
                    user_prompt,
                    output_schema,
                    use_json_schema=True,
                )
            except Exception as exc:
                logger.warning(
                    (
                        "json_schema strategy failed, falling back to prompt_json | "
                        "model=%s | provider=%s | error=%s"
                    ),
                    config.model,
                    config.provider,
                    str(exc),
                    extra={"error": str(exc)},
                )
                return self._call_openai_compatible(
                    config,
                    system_prompt,
                    user_prompt,
                    output_schema,
                    use_json_schema=False,
                )

        return self._call_openai_compatible(
            config,
            system_prompt,
            user_prompt,
            output_schema,
            use_json_schema=False,
        )

    def _call_openai_compatible(
        self,
        config: AgentModelConfig,
        system_prompt: str,
        user_prompt: str,
        output_schema: type[BaseModel],
        *,
        use_json_schema: bool,
    ) -> BaseModel:
        schema = output_schema.model_json_schema()
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        if not use_json_schema:
            messages[-1]["content"] = (
                f"{user_prompt}\n\n"
                "请严格只输出一个 JSON 对象。不要输出 Markdown，不要解释，"
                "不要在 JSON 外添加任何文字。"
                f" 输出必须满足这个 JSON Schema：{json.dumps(schema, ensure_ascii=False)}"
            )

        payload: dict[str, Any] = {
            "model": config.model,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "messages": messages,
        }
        if use_json_schema:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": output_schema.__name__,
                    "schema": schema,
                    "strict": True,
                },
            }

        body = json.dumps(payload).encode("utf-8")
        request = Request(
            url=f"{config.base_url.rstrip('/')}/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config.api_key}",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=config.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise LLMClientError(f"HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise LLMClientError(f"Network error: {exc}") from exc

        data = json.loads(raw)
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        if isinstance(content, list):
            content = "".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in content
            )
        if not content:
            raise LLMClientError(f"Empty model content: {data}")

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            extracted = self._extract_json_object(content)
            if extracted is None:
                raise LLMClientError(f"Model returned non-JSON content: {content}") from exc
            parsed = extracted

        return output_schema.model_validate(parsed)

    @staticmethod
    def _extract_json_object(content: str) -> dict[str, Any] | None:
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None
        try:
            return json.loads(content[start : end + 1])
        except json.JSONDecodeError:
            return None
