import pytest
import base64
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
API_KEY = "test-api-key"  # Should match your test config

def test_health_check():
    response = client.get(
        "/api/v1/health",
        headers={"X-API-Key": API_KEY}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "model_loaded" in response.json()

def test_chat_json():
    response = client.post(
        "/api/v1/chat",
        json={"text": "Hello, world!", "return_audio": False},
        headers={"X-API-Key": API_KEY}
    )
    assert response.status_code == 200
    data = response.json()
    assert "text" in data
    assert data["model_loaded"] is True

def test_chat_form_data():
    response = client.post(
        "/api/v1/chat",
        data={"text": "Hello, world!", "return_audio": "false"},
        headers={"X-API-Key": API_KEY}
    )
    assert response.status_code == 200
    data = response.json()
    assert "text" in data
    assert data["model_loaded"] is True

def test_chat_audio():
    with open("tests/test_audio.wav", "rb") as f:
        response = client.post(
            "/api/v1/chat",
            files={"audio": f},
            data={"return_audio": "true"},
            headers={"X-API-Key": API_KEY}
        )
    assert response.status_code == 200
    data = response.json()
    assert "audio" in data
    # Audio will be None if TTS is not configured (no API key)
    # If audio is provided, it should be base64 string
    if data["audio"] is not None:
        assert isinstance(data["audio"], str)  # Should be base64

def test_invalid_api_key():
    response = client.get(
        "/api/v1/health",
        headers={"X-API-Key": "invalid-key"}
    )
    assert response.status_code == 401
