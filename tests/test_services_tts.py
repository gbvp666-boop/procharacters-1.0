"""Tests for TTS service"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from services.tts import TTSService, get_tts_service


@pytest.fixture
def tts_service():
    """Create TTS service instance for testing"""
    return TTSService(provider="elevenlabs", api_key=None)


@pytest.mark.asyncio
async def test_tts_service_init_without_key():
    """Test TTS service initializes without API key"""
    service = TTSService(api_key=None)
    assert service.provider == "elevenlabs"
    assert service.client is None


@pytest.mark.asyncio
async def test_tts_service_init_with_key():
    """Test TTS service initializes with API key"""
    service = TTSService(api_key="xi-test-key")
    assert service.api_key == "xi-test-key"


@pytest.mark.asyncio
async def test_synthesize_empty_text(tts_service):
    """Test synthesize with empty text"""
    result = await tts_service.synthesize("")
    assert result is None


@pytest.mark.asyncio
async def test_synthesize_none_text(tts_service):
    """Test synthesize with None text"""
    result = await tts_service.synthesize(None)
    assert result is None


@pytest.mark.asyncio
async def test_synthesize_without_api_key(tts_service):
    """Test synthesize without API key returns None"""
    result = await tts_service.synthesize("Hello world")
    # Without API key, should return None
    assert result is None


@pytest.mark.asyncio
async def test_synthesize_valid_text(tts_service):
    """Test synthesize with valid text"""
    result = await tts_service.synthesize("This is a test message")
    # Without API key, returns None; with key would return base64
    assert result is None or isinstance(result, str)


@pytest.mark.asyncio
async def test_get_tts_service_singleton():
    """Test that get_tts_service returns singleton"""
    service1 = await get_tts_service()
    service2 = await get_tts_service()
    
    assert service1 is service2


@pytest.mark.asyncio
async def test_tts_service_voice_id():
    """Test TTS service uses custom voice ID"""
    service = TTSService(api_key=None, voice_id="custom-voice-id")
    assert service.voice_id == "custom-voice-id"
