"""ForgeOS API settings — everything via environment (Rule: no secrets in code)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    forge_env: str = "development"
    database_url: str = "postgresql+psycopg://forgeos:change-me-in-.env@postgres:5432/forgeos"
    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"

    forge_secret_key: str = "change-me"
    github_pat: str = ""

    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_timeout_s: int = 120
    llm_max_tokens: int = 4096

    sandbox_image: str = "forgeos/sandbox-runner:latest"
    sandbox_default_policy: str = "SAFE_EXECUTION"
    sandbox_timeout_s: int = 600
    sandbox_memory: str = "2g"
    sandbox_cpus: float = 2.0

    otel_enabled: bool = False


settings = Settings()
