"""Tests for STT service"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from io import BytesIO
from services.stt import STTService, get_stt_service


@pytest.fixture
def stt_service():
    """Create STT service instance for testing"""
    return STTService(provider="openai", api_key=None)


@pytest.fixture
def mock_audio_file():
    """Create a mock audio file"""
    audio_data = BytesIO(b"fake_audio_data")
    audio_data.name = "test_audio.wav"
    return audio_data


@pytest.mark.asyncio
async def test_stt_service_init_without_key():
    """Test STT service initializes without API key"""
    service = STTService(api_key=None)
    assert service.provider == "openai"
    assert service.client is None


@pytest.mark.asyncio
async def test_stt_service_init_with_key():
    """Test STT service initializes with API key"""
    service = STTService(api_key="sk-test-key")
    assert service.api_key == "sk-test-key"


@pytest.mark.asyncio
async def test_transcribe_without_api_key(stt_service, mock_audio_file):
    """Test transcribe with mock returns placeholder"""
    result = await stt_service.transcribe(mock_audio_file)
    
    assert result is not None
    assert isinstance(result, str)
    assert "[Mock transcription]" in result or len(result) > 0


@pytest.mark.asyncio
async def test_transcribe_with_invalid_file(stt_service):
    """Test transcribe with invalid file"""
    mock_file = MagicMock()
    mock_file.read = AsyncMock(return_value=b"")
    
    result = await stt_service.transcribe(mock_file)
    assert result is not None


@pytest.mark.asyncio
async def test_get_stt_service_singleton():
    """Test that get_stt_service returns singleton"""
    service1 = await get_stt_service()
    service2 = await get_stt_service()
    
    assert service1 is service2


@pytest.mark.asyncio
async def test_stt_service_error_handling(stt_service):
    """Test STT service error handling"""
    mock_file = MagicMock()
    mock_file.read = AsyncMock(side_effect=Exception("Read error"))
    
    result = await stt_service.transcribe(mock_file)
    assert result is not None
    assert isinstance(result, str)
