"""Thin async httpx client for Groq OpenAI-compatible chat completions."""

from typing import Any, Literal

import httpx
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMError(RuntimeError):
    """Base error for LLM client failures."""


class LLMRateLimitError(LLMError):
    """Raised when both primary and fallback models return HTTP 429."""


class LLMUnavailableError(LLMError):
    """Raised when the LLM provider is unreachable or returns a non-429 error."""


class LLMSettings(BaseSettings):
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_api_key: str = ""
    groq_fast_model: str = "openai/gpt-oss-20b"
    groq_reasoning_model: str = "openai/gpt-oss-120b"
    groq_fallback_model: str = "qwen/qwen3.8-27b"
    groq_timeout_sec: float = 30.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class LLMResponse(BaseModel):
    content: str
    model_used: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    used_fallback: bool = False


class GroqClient:
    """Async OpenAI-compatible LLM client with config-driven models and 429 fallback."""

    def __init__(
        self,
        settings: LLMSettings | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.settings = settings or LLMSettings()
        self._transport = transport

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.settings.groq_api_key:
            headers["Authorization"] = f"Bearer {self.settings.groq_api_key}"
        return headers

    async def _post_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> httpx.Response:
        url = f"{self.settings.groq_base_url.rstrip('/')}/chat/completions"
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        try:
            async with httpx.AsyncClient(
                headers=self._headers(),
                timeout=self.settings.groq_timeout_sec,
                transport=self._transport,
            ) as client:
                return await client.post(url, json=payload)
        except httpx.RequestError as exc:
            raise LLMUnavailableError(f"LLM request failed: {type(exc).__name__}") from exc

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        tier: Literal["fast", "reasoning"] = "fast",
        model: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 512,
    ) -> LLMResponse:
        """Send chat completion request, falling back once on HTTP 429."""
        primary = model or (
            self.settings.groq_reasoning_model
            if tier == "reasoning"
            else self.settings.groq_fast_model
        )
        resp = await self._post_chat(
            model=primary, messages=messages, temperature=temperature, max_tokens=max_tokens
        )
        used_fallback = False
        active_model = primary

        if resp.status_code == 429:
            fallback = self.settings.groq_fallback_model
            if fallback == primary or not fallback:
                raise LLMRateLimitError("LLM rate limited with no distinct fallback model")
            used_fallback = True
            active_model = fallback
            resp = await self._post_chat(
                model=fallback, messages=messages, temperature=temperature, max_tokens=max_tokens
            )
            if resp.status_code == 429:
                raise LLMRateLimitError("LLM rate limited on both primary and fallback models")

        if resp.status_code >= 400:
            raise LLMUnavailableError(f"LLM provider returned HTTP {resp.status_code}")

        data = resp.json()
        usage = data.get("usage") or {}
        content = str(data["choices"][0]["message"]["content"])
        return LLMResponse(
            content=content,
            model_used=str(data.get("model") or active_model),
            prompt_tokens=int(usage.get("prompt_tokens") or 0),
            completion_tokens=int(usage.get("completion_tokens") or 0),
            used_fallback=used_fallback,
        )

