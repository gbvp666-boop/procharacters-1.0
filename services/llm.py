"""LLM service for generating responses with context."""

import logging
from typing import Dict, List, Optional

from config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with LLM providers."""

    def __init__(self, provider: str = None, api_key: str = None, model: str = None):
        self.provider = provider or settings.LLM_PROVIDER
        self.model = model or settings.OPENAI_MODEL
        self.api_key = api_key or settings.OPENAI_API_KEY

        if not self.api_key and self.provider == "openai":
            logger.warning(
                "OpenAI API key not configured. LLM responses will be mocked."
            )

        self._init_provider()

    def _init_provider(self):
        """Initialize the LLM provider."""
        if self.provider == "openai":
            try:
                from openai import AsyncOpenAI

                self.client = (
                    AsyncOpenAI(api_key=self.api_key) if self.api_key else None
                )
            except ImportError:
                logger.warning(
                    "OpenAI package not installed. Install with: pip install openai"
                )
                self.client = None
        else:
            logger.warning(
                f"Unknown LLM provider: {self.provider}. Using mock responses."
            )
            self.client = None

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        """Generate a response using the LLM.

        Args:
            messages: List of messages in format [{"role": "user"/"assistant", "content": "..."}]
            temperature: Temperature for response generation (0-1)
            max_tokens: Maximum tokens in response
            system_prompt: System prompt to prepend

        Returns:
            Generated response text
        """
        temperature = temperature or settings.LLM_TEMPERATURE
        max_tokens = max_tokens or settings.LLM_MAX_TOKENS

        # Prepare messages with system prompt if provided
        api_messages = []
        if system_prompt:
            api_messages.append({"role": "system", "content": system_prompt})
        api_messages.extend(messages)

        try:
            if self.provider == "openai" and self.client:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=api_messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return response.choices[0].message.content
            else:
                # Mock response when API key not configured or provider not available
                return self._mock_response(messages)

        except Exception as e:
            logger.error(f"Error generating LLM response: {str(e)}")
            return self._mock_response(messages)

    def _mock_response(self, messages: List[Dict[str, str]]) -> str:
        """Generate a mock response for testing/demo."""
        if messages:
            last_message = messages[-1].get("content", "").lower()
            if "hello" in last_message or "hi" in last_message:
                return "Hello! I'm a ProCharacter AI assistant. I'm running in demo mode right now."
            elif "how are" in last_message:
                return "I'm doing well, thank you for asking! How can I help you today?"
            elif "who are" in last_message or "what are" in last_message:
                return "I'm an AI assistant powered by ProCharacters. I'm here to have engaging conversations with you!"

        return "I'm ready to chat! Feel free to ask me anything or just say hello."


# Singleton instance
_llm_service = None


async def get_llm_service() -> LLMService:
    """Get or create LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
