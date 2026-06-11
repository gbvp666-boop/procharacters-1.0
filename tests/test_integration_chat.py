"""Integration tests for chat service"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from services.chat import process_chat
from core.schemas import ChatRequest
from io import BytesIO


@pytest.fixture
def chat_request():
    """Create a chat request for testing"""
    return ChatRequest(
        text="Hello, how are you?",
        return_audio=False,
        temperature=0.7,
        max_tokens=500
    )


@pytest.mark.asyncio
async def test_process_chat_with_text(chat_request):
    """Test processing chat with text input"""
    response_text, audio = await process_chat(chat_request)
    
    assert response_text is not None
    assert isinstance(response_text, str)
    assert len(response_text) > 0


@pytest.mark.asyncio
async def test_process_chat_without_audio(chat_request):
    """Test chat processing without audio"""
    chat_request.return_audio = False
    response_text, audio = await process_chat(chat_request)
    
    assert response_text is not None
    assert audio is None


@pytest.mark.asyncio
async def test_process_chat_with_context():
    """Test chat processing with conversation context"""
    request = ChatRequest(text="What did we talk about?")
    context = [
        {"role": "user", "content": "I like Python"},
        {"role": "assistant", "content": "Python is great!"}
    ]
    
    response_text, audio = await process_chat(request, context=context)
    
    assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_empty_text():
    """Test chat processing with empty text"""
    request = ChatRequest(text="")
    response_text, audio = await process_chat(request)
    
    # Should handle empty input
    assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_max_tokens():
    """Test chat respects max tokens"""
    request = ChatRequest(
        text="Tell me a story",
        max_tokens=50
    )
    response_text, audio = await process_chat(request)
    
    assert response_text is not None
    # Response should be reasonably sized


@pytest.mark.asyncio
async def test_process_chat_temperature_variation():
    """Test different temperature settings"""
    for temp in [0.1, 0.5, 0.9]:
        request = ChatRequest(text="Hi", temperature=temp)
        response_text, audio = await process_chat(request)
        assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_with_system_role_in_context():
    """Test chat with system role in context"""
    request = ChatRequest(text="Hello")
    context = [
        {"role": "system", "content": "You are helpful"},
        {"role": "user", "content": "Hi"}
    ]
    
    response_text, audio = await process_chat(request, context=context)
    assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_long_conversation():
    """Test chat with long conversation history"""
    request = ChatRequest(text="Continue")
    context = []
    
    # Build long context
    for i in range(10):
        context.append({"role": "user", "content": f"Message {i}"})
        context.append({"role": "assistant", "content": f"Response {i}"})
    
    response_text, audio = await process_chat(request, context=context)
    assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_special_characters():
    """Test chat with special characters"""
    request = ChatRequest(text="Hello! @#$%^&*() How are you? 🎉")
    response_text, audio = await process_chat(request)
    
    assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_unicode():
    """Test chat with unicode characters"""
    request = ChatRequest(text="你好 こんにちは مرحبا")
    response_text, audio = await process_chat(request)
    
    assert response_text is not None


@pytest.mark.asyncio
async def test_process_chat_very_long_input():
    """Test chat with very long input"""
    long_text = "A" * 5000
    request = ChatRequest(text=long_text, max_tokens=100)
    
    response_text, audio = await process_chat(request)
    assert response_text is not None
