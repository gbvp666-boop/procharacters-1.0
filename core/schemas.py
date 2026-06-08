from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    text: Optional[str] = Field(None, description="Input text (if not using audio)")
    return_audio: bool = Field(True, description="Whether to return audio response")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=1.0, description="LLM temperature")
    max_tokens: Optional[int] = Field(1000, ge=1, le=4000, description="Maximum tokens to generate")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Conversation context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Hello, how are you?",
                "return_audio": False,
                "temperature": 0.7,
                "max_tokens": 500
            }
        }

class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    text: str = Field(..., description="Generated response text")
    audio: Optional[str] = Field(None, description="Audio response as base64-encoded string")
    input_text: Optional[str] = Field(None, description="Transcribed or input text")
    context: Optional[Dict[str, Any]] = Field(None, description="Conversation context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "I'm doing well, thank you for asking!",
                "audio": None,
                "input_text": "Hello, how are you?"
            }
        }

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
