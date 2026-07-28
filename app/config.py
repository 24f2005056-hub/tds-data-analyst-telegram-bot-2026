from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    public_base_url: str = Field(default="http://localhost:8000", alias="PUBLIC_BASE_URL")
    webhook_secret: str = Field(default="", alias="WEBHOOK_SECRET")
    reply_contract: Literal["wrapped", "answer_only"] = Field(default="wrapped", alias="REPLY_CONTRACT")
    openai_model: str = Field(default="gpt-5.6-sol", alias="OPENAI_MODEL")
    log_path: str = Field(default="data/run.jsonl", alias="LOG_PATH")
    max_history_messages: int = Field(default=8, alias="MAX_HISTORY_MESSAGES")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("public_base_url")
    @classmethod
    def strip_trailing_slash(cls, value: str) -> str:
        return value.rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
