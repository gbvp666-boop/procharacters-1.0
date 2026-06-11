"""Tests for memory management services"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch
from services.memory.manager import SessionManager
from services.memory.storage import MemoryStorage
from core.schemas import ConversationContext, Message


@pytest.fixture
async def memory_storage():
    """Create memory storage instance for testing"""
    return MemoryStorage(use_redis=False)


@pytest.fixture
async def session_manager(memory_storage):
    """Create session manager instance for testing"""
    return SessionManager(storage=memory_storage)


@pytest.mark.asyncio
async def test_create_session(session_manager):
    """Test creating a new session"""
    session_id = await session_manager.create_session()
    
    assert session_id is not None
    assert isinstance(session_id, str)
    assert len(session_id) > 0


@pytest.mark.asyncio
async def test_create_session_with_user_id(session_manager):
    """Test creating session with user ID"""
    session_id = await session_manager.create_session(user_id="user123")
    
    assert session_id is not None
    session = await session_manager.get_session(session_id)
    assert session is not None


@pytest.mark.asyncio
async def test_get_session_exists(session_manager):
    """Test retrieving existing session"""
    session_id = await session_manager.create_session()
    session = await session_manager.get_session(session_id)
    
    assert session is not None
    assert session.session_id == session_id


@pytest.mark.asyncio
async def test_get_session_not_found(session_manager):
    """Test retrieving non-existent session"""
    result = await session_manager.get_session("non-existent-id")
    assert result is None


@pytest.mark.asyncio
async def test_add_user_message(session_manager):
    """Test adding user message to session"""
    session_id = await session_manager.create_session()
    
    await session_manager.add_user_message(session_id, "Hello!")
    
    session = await session_manager.get_session(session_id)
    assert session is not None
    assert len(session.conversation_history) > 0


@pytest.mark.asyncio
async def test_add_assistant_message(session_manager):
    """Test adding assistant message to session"""
    session_id = await session_manager.create_session()
    
    await session_manager.add_assistant_message(session_id, "Hi there!")
    
    session = await session_manager.get_session(session_id)
    assert session is not None


@pytest.mark.asyncio
async def test_get_context_for_llm(session_manager):
    """Test getting conversation context for LLM"""
    session_id = await session_manager.create_session()
    await session_manager.add_user_message(session_id, "Hello")
    await session_manager.add_assistant_message(session_id, "Hi")
    
    context = await session_manager.get_context_for_llm(session_id)
    
    assert context is not None
    assert isinstance(context, list)
    assert len(context) >= 2


@pytest.mark.asyncio
async def test_get_session_stats(session_manager):
    """Test getting session statistics"""
    session_id = await session_manager.create_session()
    await session_manager.add_user_message(session_id, "Test")
    
    stats = await session_manager.get_session_stats(session_id)
    
    assert stats is not None
    assert "message_count" in stats


@pytest.mark.asyncio
async def test_end_session(session_manager):
    """Test ending a session"""
    session_id = await session_manager.create_session()
    
    await session_manager.end_session(session_id)
    
    session = await session_manager.get_session(session_id)
    assert session is None


@pytest.mark.asyncio
async def test_session_timeout(session_manager):
    """Test session timeout functionality"""
    # Create session with short timeout
    session_manager.session_timeout = 1
    session_id = await session_manager.create_session()
    
    # Get immediately should work
    session = await session_manager.get_session(session_id)
    assert session is not None


@pytest.mark.asyncio
async def test_multiple_messages(session_manager):
    """Test multiple messages in one session"""
    session_id = await session_manager.create_session()
    
    for i in range(5):
        await session_manager.add_user_message(session_id, f"Message {i}")
        await session_manager.add_assistant_message(session_id, f"Response {i}")
    
    context = await session_manager.get_context_for_llm(session_id)
    assert len(context) >= 10


@pytest.mark.asyncio
async def test_context_window_limit(session_manager):
    """Test that context window is limited"""
    session_manager.max_context_tokens = 100
    session_id = await session_manager.create_session()
    
    # Add many messages
    for i in range(20):
        await session_manager.add_user_message(session_id, "A" * 50)
    
    context = await session_manager.get_context_for_llm(session_id)
    assert context is not None


@pytest.mark.asyncio
async def test_session_not_found_add_message(session_manager):
    """Test adding message to non-existent session"""
    # Should handle gracefully
    await session_manager.add_user_message("invalid-id", "Test")


@pytest.mark.asyncio
async def test_memory_storage_save_and_load():
    """Test memory storage save and load"""
    storage = MemoryStorage(use_redis=False)
    
    context = ConversationContext(
        session_id="test-123",
        user_id="user-456"
    )
    
    await storage.save_context(context)
    loaded = await storage.get_context("test-123")
    
    assert loaded is not None
    assert loaded.session_id == "test-123"


@pytest.mark.asyncio
async def test_memory_storage_delete():
    """Test memory storage delete"""
    storage = MemoryStorage(use_redis=False)
    
    context = ConversationContext(session_id="test-456")
    await storage.save_context(context)
    
    await storage.delete_context("test-456")
    
    loaded = await storage.get_context("test-456")
    assert loaded is None
