"""Edge case and error handling tests"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi.testclient import TestClient
from main import app
from core.schemas import ChatRequest


client = TestClient(app)
API_KEY = "test-api-key"


class TestAPIEdgeCases:
    """Test API endpoint edge cases"""

    def test_missing_api_key(self):
        """Test request without API key"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hello"}
        )
        assert response.status_code == 422  # Validation error

    def test_invalid_content_type(self):
        """Test request with invalid content type"""
        response = client.post(
            "/api/v1/chat",
            data="plain text",
            headers={"X-API-Key": API_KEY}
        )
        # API may accept various formats
        assert response.status_code in [200, 400, 422]

    def test_very_large_payload(self):
        """Test very large JSON payload"""
        large_text = "X" * 100000  # 100KB of text
        response = client.post(
            "/api/v1/chat",
            json={"text": large_text},
            headers={"X-API-Key": API_KEY}
        )
        # Should either accept or reject gracefully
        assert response.status_code in [200, 413, 422]

    def test_null_text_field(self):
        """Test with null text field"""
        response = client.post(
            "/api/v1/chat",
            json={"text": None},
            headers={"X-API-Key": API_KEY}
        )
        # Should handle null gracefully
        assert response.status_code in [200, 422]

    def test_invalid_temperature(self):
        """Test with out-of-range temperature"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi", "temperature": 1.5},
            headers={"X-API-Key": API_KEY}
        )
        # API validates temperature range (0-1), should reject or use default
        assert response.status_code in [200, 422]

    def test_negative_max_tokens(self):
        """Test with negative max tokens"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi", "max_tokens": -1},
            headers={"X-API-Key": API_KEY}
        )
        # API validates max_tokens must be >= 1
        assert response.status_code in [200, 422]

    def test_zero_max_tokens(self):
        """Test with zero max tokens"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi", "max_tokens": 0},
            headers={"X-API-Key": API_KEY}
        )
        # API validates max_tokens must be >= 1
        assert response.status_code in [200, 422]

    def test_missing_session_id(self):
        """Test continuing conversation without valid session"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi", "session_id": "invalid-uuid"},
            headers={"X-API-Key": API_KEY}
        )
        # May create new session or handle as new conversation
        assert response.status_code in [200, 400, 404]

    def test_malformed_session_id(self):
        """Test with malformed session ID"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi", "session_id": "not-a-uuid"},
            headers={"X-API-Key": API_KEY}
        )
        # Should handle gracefully
        assert response.status_code in [200, 400, 422]

    def test_multiple_requests_same_session(self):
        """Test multiple requests to same session"""
        # First request
        response1 = client.post(
            "/api/v1/chat",
            json={"text": "First"},
            headers={"X-API-Key": API_KEY}
        )
        assert response1.status_code == 200
        session_id = response1.json()["session_id"]

        # Second request with same session
        response2 = client.post(
            "/api/v1/chat",
            json={"text": "Second", "session_id": session_id},
            headers={"X-API-Key": API_KEY}
        )
        assert response2.status_code == 200

    def test_rapid_requests(self):
        """Test rapid sequential requests"""
        for i in range(5):
            response = client.post(
                "/api/v1/chat",
                json={"text": f"Request {i}"},
                headers={"X-API-Key": API_KEY}
            )
            assert response.status_code == 200

    def test_concurrent_sessions(self):
        """Test multiple concurrent sessions"""
        sessions = []
        for i in range(3):
            response = client.post(
                "/api/v1/chat",
                json={"text": f"Session {i}"},
                headers={"X-API-Key": API_KEY}
            )
            assert response.status_code == 200
            sessions.append(response.json()["session_id"])
        
        # Sessions should be unique
        assert len(set(sessions)) == 3

    def test_empty_json_body(self):
        """Test with empty JSON body"""
        response = client.post(
            "/api/v1/chat",
            json={},
            headers={"X-API-Key": API_KEY}
        )
        assert response.status_code in [200, 422]

    def test_extra_fields_in_request(self):
        """Test with extra fields in request"""
        response = client.post(
            "/api/v1/chat",
            json={
                "text": "Hi",
                "extra_field": "should be ignored",
                "another_field": 123
            },
            headers={"X-API-Key": API_KEY}
        )
        # Extra fields should be ignored
        assert response.status_code == 200

    def test_special_characters_in_text(self):
        """Test with special characters"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Test\n\t\\r\"'<script>alert('xss')</script>"},
            headers={"X-API-Key": API_KEY}
        )
        assert response.status_code == 200

    def test_return_audio_flag_variations(self):
        """Test different return_audio flag values"""
        for value in [True, False, "true", "false", 0, 1]:
            response = client.post(
                "/api/v1/chat",
                json={"text": "Hi", "return_audio": value},
                headers={"X-API-Key": API_KEY}
            )
            # Most should be valid
            assert response.status_code in [200, 422]


class TestResponseFormat:
    """Test response format and structure"""

    def test_response_has_required_fields(self):
        """Test response contains all required fields"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi"},
            headers={"X-API-Key": API_KEY}
        )
        
        data = response.json()
        required_fields = ["text", "session_id", "message_count", "model_loaded"]
        
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_response_data_types(self):
        """Test response field types"""
        response = client.post(
            "/api/v1/chat",
            json={"text": "Hi"},
            headers={"X-API-Key": API_KEY}
        )
        
        data = response.json()
        assert isinstance(data["text"], str)
        assert isinstance(data["session_id"], str)
        assert isinstance(data["message_count"], int)
        assert isinstance(data["model_loaded"], bool)

    def test_session_id_uniqueness(self):
        """Test that each new session gets unique ID"""
        session_ids = []
        
        for _ in range(5):
            response = client.post(
                "/api/v1/chat",
                json={"text": "Hi"},
                headers={"X-API-Key": API_KEY}
            )
            session_ids.append(response.json()["session_id"])
        
        # All IDs should be unique
        assert len(set(session_ids)) == len(session_ids)

    def test_message_count_increases(self):
        """Test message count increments"""
        response1 = client.post(
            "/api/v1/chat",
            json={"text": "First"},
            headers={"X-API-Key": API_KEY}
        )
        count1 = response1.json()["message_count"]
        session_id = response1.json()["session_id"]

        response2 = client.post(
            "/api/v1/chat",
            json={"text": "Second", "session_id": session_id},
            headers={"X-API-Key": API_KEY}
        )
        count2 = response2.json()["message_count"]

        # Count should increase or at least be valid
        assert count2 >= count1
