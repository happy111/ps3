from functools import lru_cache
from typing import Literal, Self

from pydantic import model_validator
from backend_lambda.core.logger import get_logger
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)
from pathlib import Path

logger = get_logger(__name__)
class Settings(BaseSettings):
    

    app_name: str = "PSD Workflow API"
    app_version: str = "1.0.0"

    environment: Literal[
        "local", "dev", "qa", "staging", "prod"
    ] = "local"

    auth_mode: Literal["demo", "entra"] = "demo"

    log_level: Literal[
        "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
    ] = "INFO"

    aws_region: str = "us-east-1"

    backend_state_table_name: str | None = None
    agent_state_table_name: str | None = None
    dynamodb_endpoint_url: str | None = None
    model_config = SettingsConfigDict(
        env_prefix="PSD_",
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
        )

    @model_validator(mode="after")
    def validate_environment(self) -> Self:

        if (
            self.environment != "local"
            and self.auth_mode == "demo"
        ):
            logger.warning(self.dynamodb_endpoint_url)
            logger.warning(
                "Demo authentication is not allowed in environment: %s",
                self.environment,
            )
            raise ValueError(
                "Demo authentication is allowed "
                "only in the local environment."
            )

        if self.environment != "local" and not self.dynamodb_endpoint_url:

            raise ValueError(
                "DynamoDB endpoint URL must be set for non-local environments."
            )

        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()