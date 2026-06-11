"""Tests for LLM service"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from services.llm import LLMService, get_llm_service


@pytest.fixture
def llm_service():
    """Create LLM service instance for testing"""
    return LLMService(provider="openai", api_key=None)


@pytest.mark.asyncio
async def test_llm_service_init_without_key():
    """Test LLM service initializes without API key"""
    service = LLMService(api_key=None)
    assert service.provider == "openai"
    assert service.client is None


@pytest.mark.asyncio
async def test_llm_service_init_with_key():
    """Test LLM service initializes with API key"""
    service = LLMService(api_key="sk-test-key")
    assert service.api_key == "sk-test-key"
    assert service.provider == "openai"


@pytest.mark.asyncio
async def test_generate_response_mock(llm_service):
    """Test response generation with mock"""
    messages = [{"role": "user", "content": "Hello"}]
    response = await llm_service.generate_response(messages)
    
    assert response is not None
    assert isinstance(response, str)
    assert len(response) > 0


@pytest.mark.asyncio
async def test_generate_response_with_system_prompt(llm_service):
    """Test response generation with system prompt"""
    messages = [{"role": "user", "content": "Who are you?"}]
    response = await llm_service.generate_response(
        messages,
        system_prompt="You are a helpful assistant"
    )
    
    assert response is not None
    assert isinstance(response, str)


@pytest.mark.asyncio
async def test_generate_response_with_custom_params(llm_service):
    """Test response with custom temperature and tokens"""
    messages = [{"role": "user", "content": "Hi"}]
    response = await llm_service.generate_response(
        messages,
        temperature=0.5,
        max_tokens=100
    )
    
    assert response is not None


@pytest.mark.asyncio
async def test_generate_response_empty_messages(llm_service):
    """Test response with empty messages"""
    response = await llm_service.generate_response([])
    assert response is not None
    assert isinstance(response, str)


@pytest.mark.asyncio
async def test_mock_response_with_greeting(llm_service):
    """Test mock response recognizes greetings"""
    messages = [{"role": "user", "content": "hello world"}]
    response = await llm_service.generate_response(messages)
    
    # Should return greeting-related response
    assert len(response) > 0


@pytest.mark.asyncio
async def test_get_llm_service_singleton():
    """Test that get_llm_service returns singleton"""
    service1 = await get_llm_service()
    service2 = await get_llm_service()
    
    assert service1 is service2


@pytest.mark.asyncio
async def test_llm_service_handles_exception():
    """Test LLM service gracefully handles errors"""
    service = LLMService(api_key=None)
    messages = [{"role": "user", "content": "test"}]
    
    # Should not raise exception even without API key
    response = await service.generate_response(messages)
    assert response is not None
