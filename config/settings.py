"""
Application settings — loaded from .env via pydantic-settings.
All agents import from here; never hardcode values elsewhere.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    # ── LLM (OpenAI GPT-4o-mini) ──────────────────────────
    openai_api_key:           str   = Field("",       alias="OPENAI_API_KEY")
    llm_model:                str   = "gpt-4o-mini"
    llm_temperature_creative: float = 0.8
    llm_temperature_eval:     float = 0.1
    llm_max_tokens:           int   = 2000

    # ── Memory ────────────────────────────────────────────
    redis_url:           str = Field("redis://localhost:6379/0", alias="REDIS_URL")
    chroma_persist_dir:  str = Field("./chroma_db",              alias="CHROMA_PERSIST_DIR")
    session_ttl:         int = Field(3600,                       alias="SESSION_TTL_SECONDS")

    # ── Optional tool APIs ────────────────────────────────
    godaddy_api_key:    str = Field("", alias="GODADDY_API_KEY")
    godaddy_api_secret: str = Field("", alias="GODADDY_API_SECRET")
    tavily_api_key:     str = Field("", alias="TAVILY_API_KEY")
    serpapi_key:        str = Field("", alias="SERPAPI_KEY")

    # ── App ───────────────────────────────────────────────
    app_env:              str = Field("development", alias="APP_ENV")
    log_level:            str = Field("INFO",        alias="LOG_LEVEL")
    max_revision_cycles:  int = Field(3,             alias="MAX_REVISION_CYCLES")
    api_port:             int = Field(8000,          alias="API_PORT")
    streamlit_port:       int = Field(8501,          alias="STREAMLIT_PORT")

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )


settings = Settings()
