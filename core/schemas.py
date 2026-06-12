from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# Existing schemas
class ChatRequest(BaseModel):
    """Request schema for chat endpoint.

    Use this schema to send messages to the ProCharacters API.
    Supports text input, audio input, or conversation continuation.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "text": "Hello, how are you?",
                "return_audio": False,
                "temperature": 0.7,
                "max_tokens": 500,
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
            }
        }
    )

    text: Optional[str] = Field(
        None, description="Input text message (required if not using audio input)"
    )
    return_audio: bool = Field(
        False,
        description="Whether to return audio response (requires TTS configuration)",
    )
    temperature: Optional[float] = Field(
        0.7,
        ge=0.0,
        le=1.0,
        description="LLM temperature for response randomness (0=deterministic, 1=creative)",
    )
    max_tokens: Optional[int] = Field(
        1000, ge=1, le=4000, description="Maximum tokens in generated response"
    )
    context: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="Additional conversation context metadata"
    )
    session_id: Optional[str] = Field(
        None, description="Session ID for multi-turn conversations (UUID format)"
    )


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "text": "I'm doing well, thank you for asking!",
                "audio": None,
                "input_text": "Hello, how are you?",
                "session_id": "uuid-string",
                "message_count": 2,
                "model_loaded": True,
            }
        }
    )

    text: str = Field(..., description="Generated response text")
    audio: Optional[str] = Field(
        None, description="Audio response as base64-encoded string"
    )
    input_text: Optional[str] = Field(None, description="Transcribed or input text")
    context: Optional[Dict[str, Any]] = Field(None, description="Conversation context")
    session_id: str = Field(..., description="Session ID for conversation tracking")
    message_count: int = Field(0, description="Number of messages in session")
    model_loaded: bool = Field(True, description="Whether the LLM model is loaded")


class LLMRequest(BaseModel):
    """Request schema for LLM service."""

    text: str = Field(..., description="Input text to generate response for")
    temperature: float = Field(0.7, ge=0.0, le=1.0)
    max_tokens: int = Field(1000, ge=1, le=4000)
    context: Optional[Dict[str, Any]] = Field(None, description="Conversation context")


class LLMResponse(BaseModel):
    """Response schema from LLM service."""

    text: str = Field(..., description="Generated text")
    input_tokens: int = Field(0, description="Number of input tokens")
    output_tokens: int = Field(0, description="Number of output tokens")
    context: Optional[Dict[str, Any]] = Field(None, description="Updated context")


class HealthCheck(BaseModel):
    """Health check response."""

    status: str = Field("ok", description="Service status")
    version: str = Field("0.1.0", description="API version")
    model_loaded: bool = Field(False, description="Whether LLM model is loaded")


# Memory-related schemas
class Message(BaseModel):
    """Represents a single message in conversation history."""

    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When message was created",
    )


class ConversationContext(BaseModel):
    """Stores conversation session and history."""

    model_config = ConfigDict(json_encoders={datetime: lambda v: v.isoformat()})

    session_id: str = Field(..., description="Unique session identifier")
    user_id: Optional[str] = Field(None, description="Optional user identifier")
    conversation_history: List[Message] = Field(
        default_factory=list, description="List of messages in conversation"
    )
    context_window: int = Field(4000, description="Maximum token context window")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Session creation time",
    )
    last_active: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Last activity timestamp",
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional session metadata"
    )


class SessionMetadata(BaseModel):
    """Metadata about a conversation session."""

    session_id: str = Field(..., description="Session identifier")
    user_id: Optional[str] = Field(None, description="Associated user ID")
    created_at: datetime = Field(..., description="When session was created")
    last_active: datetime = Field(..., description="Last activity timestamp")
    message_count: int = Field(0, description="Number of messages in session")
    estimated_tokens: int = Field(0, description="Estimated token usage")
