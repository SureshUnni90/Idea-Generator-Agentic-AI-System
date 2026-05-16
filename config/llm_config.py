"""
LLM configuration helpers.
All agents call get_llm_config() — change model here to affect the whole system.
"""
from config.settings import settings


def get_llm_config(temperature: float = None) -> dict:
    return {
        "model":       settings.llm_model,          # gpt-4o-mini
        "api_key":     settings.openai_api_key,
        "temperature": temperature if temperature is not None else settings.llm_temperature_creative,
        "max_tokens":  settings.llm_max_tokens,
    }


LLM_CREATIVE = get_llm_config(settings.llm_temperature_creative)
LLM_EVAL     = get_llm_config(settings.llm_temperature_eval)
