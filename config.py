"""Configuration management for ProCharacters API."""

from typing import Optional

from pydantic import Field

# For Pydantic v2+, BaseSettings is in pydantic_settings
try:
    from pydantic_settings import BaseSettings
except ImportError:
    # Fallback for Pydantic v1
    from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    API_KEY_SECRET: str = Field(
        default="test-api-key", description="Secret API key for authentication"
    )
    DEBUG: bool = Field(default=True, description="Debug mode")

    # LLM Configuration
    LLM_PROVIDER: str = Field(
        default="openai", description="LLM provider (openai, anthropic, etc.)"
    )
    OPENAI_API_KEY: str = Field(default="", description="OpenAI API key")
    OPENAI_MODEL: str = Field(
        default="gpt-4-turbo-preview", description="OpenAI model to use"
    )
    LLM_TEMPERATURE: float = Field(
        default=0.7, ge=0.0, le=1.0, description="LLM temperature"
    )
    LLM_MAX_TOKENS: int = Field(
        default=1000, ge=1, le=4000, description="Max tokens for LLM"
    )

    # STT Configuration
    STT_PROVIDER: str = Field(
        default="openai", description="STT provider (openai, google, etc.)"
    )

    # TTS Configuration
    TTS_PROVIDER: str = Field(
        default="elevenlabs", description="TTS provider (elevenlabs, google, etc.)"
    )
    ELEVENLABS_API_KEY: str = Field(default="", description="ElevenLabs API key")
    ELEVENLABS_VOICE_ID: str = Field(
        default="21m00Tcm4TlvDq8ikWAM", description="ElevenLabs voice ID"
    )

    # Memory/Session Configuration
    REDIS_URL: Optional[str] = Field(default=None, description="Redis connection URL")
    USE_REDIS: bool = Field(default=False, description="Use Redis for session storage")
    SESSION_TIMEOUT: int = Field(
        default=1800, description="Session timeout in seconds (30 min default)"
    )
    MAX_CONTEXT_TOKENS: int = Field(
        default=4000, description="Max tokens in conversation context"
    )
    MAX_MESSAGES_PER_SESSION: int = Field(
        default=50, description="Max messages to store per session"
    )

    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Load settings from environment
settings = Settings()
