"""Global configuration using pydantic-settings."""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AgentConfig(BaseSettings):
    """Agent configuration loaded from environment and .env files."""

    model_config = SettingsConfigDict(
        env_prefix="AGENT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Skill directories
    user_skills_dir: Path = Field(
        default_factory=lambda: Path.home() / ".agent" / "skills",
        description="User-level skills directory",
    )
    local_skills_dir: Path = Field(
        default=Path("./skills"),
        description="Project-level skills directory",
    )

    # API settings
    api_host: str = Field(default="127.0.0.1", description="HTTP API host")
    api_port: int = Field(default=8080, description="HTTP API port")

    # DeepSeek settings
    deepseek_api_key: Optional[str] = Field(
        default=None,
        description="DeepSeek API key",
    )
    deepseek_base_url: str = Field(
        default="https://api.deepseek.com/v1",
        description="DeepSeek API base URL",
    )

    # Default model
    default_model: str = Field(
        default="deepseek-chat",
        description="Default DeepSeek model to use",
    )

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")

    @classmethod
    def load(cls) -> "AgentConfig":
        """Load configuration from environment."""
        return cls()
