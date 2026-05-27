from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore",
        env_prefix="" # Default behavior maps UPPER_CASE to fields
    )

    app_name: str = "Caregiver Health Form Follow-Up"
    app_env: str = "local"
    app_debug: bool = False
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    allowed_origins: list[str] = ["*"]

    database_url: str
    sync_database_url: str

    vapi_base_url: str = "https://api.vapi.ai"
    vapi_api_key: str = ""
    vapi_assistant_id: str = ""
    vapi_phone_number_id: str = ""
    vapi_webhook_secret: str = ""

    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

    call_batch_size: int = 20
    call_retry_limit: int = 3
    call_retry_delay_minutes: int = 30

    scheduler_enabled: bool = True
    scheduler_poll_seconds: int = 60
    rate_limit_per_minute: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
