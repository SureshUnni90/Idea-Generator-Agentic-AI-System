"""
BaseAgent — shared foundation for all 11 IdeaForge agents.
Provides: async LLM calls (gpt-4o-mini), JSON parsing, retry logic, logging.
"""
import asyncio
import json
import logging
from functools import wraps
from typing import Any, Optional

from openai import AsyncOpenAI
from config.settings import settings
from src.memory.shared_memory import SharedMemory

logger = logging.getLogger(__name__)


def async_retry(max_attempts: int = 3, backoff: float = 2.0):
    """Exponential backoff retry decorator for async functions."""
    def decorator(fn):
        @wraps(fn)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return await fn(*args, **kwargs)
                except Exception as exc:
                    if attempt == max_attempts - 1:
                        raise
                    wait = backoff ** attempt
                    logger.warning(f"[{fn.__name__}] attempt {attempt+1} failed ({exc}). Retry in {wait}s")
                    await asyncio.sleep(wait)
        return wrapper
    return decorator


class BaseAgent:
    """
    All 11 agents inherit from this class.
    LLM: OpenAI gpt-4o-mini (configured via OPENAI_API_KEY in .env)
    """

    AGENT_NAME:    str = "BaseAgent"
    SYSTEM_PROMPT: str = "You are a helpful AI assistant."

    def __init__(self, memory: SharedMemory, temperature: float = None):
        self.memory      = memory
        self.temperature = temperature if temperature is not None else settings.llm_temperature_creative
        self._client     = AsyncOpenAI(api_key=settings.openai_api_key)

    @async_retry(max_attempts=3, backoff=2.0)
    async def llm(self, user_prompt: str, system_prompt: str = None) -> str:
        """Plain text LLM call using gpt-4o-mini."""
        resp = await self._client.chat.completions.create(
            model=settings.llm_model,
            temperature=self.temperature,
            max_tokens=settings.llm_max_tokens,
            messages=[
                {"role": "system", "content": system_prompt or self.SYSTEM_PROMPT},
                {"role": "user",   "content": user_prompt},
            ],
        )
        return resp.choices[0].message.content or ""

    @async_retry(max_attempts=3, backoff=2.0)
    async def llm_json(self, user_prompt: str, system_prompt: str = None) -> Any:
        """LLM call that returns a parsed JSON object or list."""
        sys = (system_prompt or self.SYSTEM_PROMPT)
        sys += "\n\nReturn ONLY valid JSON. No markdown fences, no explanation, no preamble."

        raw = await self.llm(user_prompt, system_prompt=sys)
        cleaned = raw.replace("```json", "").replace("```", "").strip()

        # Pick the structure that appears FIRST in the response.
        # Otherwise a top-level object containing an inner array gets mis-parsed
        # as just that inner array (e.g. {"x": {...}, "y": [...]} returned the
        # [...] only, losing the outer object).
        obj_start = cleaned.find("{")
        arr_start = cleaned.find("[")

        if obj_start == -1 and arr_start == -1:
            self.log(f"JSON parse failed (no braces). Raw: {raw[:200]}", "warning")
            return None

        if obj_start != -1 and (arr_start == -1 or obj_start < arr_start):
            order = [("{", "}"), ("[", "]")]
        else:
            order = [("[", "]"), ("{", "}")]

        for start, end in order:
            s = cleaned.find(start)
            e = cleaned.rfind(end)
            if s != -1 and e != -1:
                try:
                    return json.loads(cleaned[s:e+1])
                except json.JSONDecodeError:
                    continue

        self.log(f"JSON parse failed. Raw: {raw[:200]}", "warning")
        return None


    @staticmethod
    def _expect_dict(value, default=None):
        """Coerce an LLM result to a dict; log if mismatched."""
        if isinstance(value, dict):
            return value
        return default if default is not None else {}

    @staticmethod
    def _expect_list(value, default=None):
        """Coerce an LLM result to a list; log if mismatched."""
        if isinstance(value, list):
            return value
        return default if default is not None else []

    async def run(self, ctx: dict = None) -> Any:
        raise NotImplementedError(f"{self.AGENT_NAME}.run() not implemented")

    def log(self, msg: str, level: str = "info"):
        getattr(logger, level)(f"[{self.AGENT_NAME}] {msg}")
