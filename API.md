# API Documentation

ProCharacters API provides conversational AI with session memory, multi-modal support, and context-aware responses.

## Base Information

- **Base URL**: `http://localhost:8000` (development) or `https://api.procharacters.cloud` (production)
- **API Version**: `1.0.0`
- **Authentication**: API Key in `X-API-Key` header
- **Content Type**: `application/json`

## Interactive Documentation

The API includes interactive documentation powered by Swagger UI and ReDoc:

- **Swagger UI**: `http://localhost:8000/docs` - Interactive endpoint testing
- **ReDoc**: `http://localhost:8000/redoc` - Alternative documentation view

## Endpoints

### Chat - Send Message

**Endpoint**: `POST /api/v1/chat`

Create a new chat or continue an existing conversation.

**Request Headers**
```
X-API-Key: your-api-key-here
Content-Type: application/json
```

**Request Body**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | Yes | Message text to send |
| `session_id` | string (UUID) | No | Session ID to continue conversation; omit for new session |
| `return_audio` | boolean | No | Generate audio response (default: false) |
| `temperature` | number | No | LLM temperature 0-1 (default: 0.7) |
| `max_tokens` | integer | No | Max response tokens 1-4000 (default: 1000) |
| `context` | object | No | Additional context metadata |

**Request Example**
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello! How are you?",
    "return_audio": false,
    "temperature": 0.7,
    "max_tokens": 500
  }'
```

**Response Body**

| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Generated response text |
| `session_id` | string | Session ID for conversation tracking |
| `audio` | string (base64) or null | Base64-encoded audio response (if requested) |
| `input_text` | string | Echoed input text |
| `message_count` | integer | Total messages in session |
| `model_loaded` | boolean | Whether LLM model is ready |

**Response Example**
```json
{
  "text": "Hello! I'm doing great, thank you for asking. How can I help you today?",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "audio": null,
  "input_text": "Hello! How are you?",
  "message_count": 1,
  "model_loaded": true
}
```

**Status Codes**
- `200 OK` - Successful request
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Invalid API key
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

---

### Continue Conversation

Use the `session_id` from the previous response to continue a conversation:

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "That sounds great!",
    "session_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

The API will maintain conversation history and context automatically.

---

### Health Check

**Endpoint**: `GET /api/v1/health`

Check API health and model status.

**Request**
```bash
curl -X GET http://localhost:8000/api/v1/health \
  -H "X-API-Key: your-api-key"
```

**Response**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "model_loaded": true
}
```

---

### Root Endpoint

**Endpoint**: `GET /`

Get API information.

**Response**
```json
{
  "name": "ProCharacters API",
  "version": "1.0.0",
  "docs": "/docs",
  "status": "running"
}
```

---

## Authentication

All endpoints require the `X-API-Key` header for authentication:

```bash
curl -X GET http://localhost:8000/api/v1/health \
  -H "X-API-Key: your-secret-api-key"
```

### API Key Management

- Set `API_KEY_SECRET` environment variable for your key
- Pass key in every request via `X-API-Key` header
- Store keys securely (use environment variables, secret management systems)
- Rotate keys regularly in production

---

## Request Examples

### Basic Chat

```python
import requests

API_KEY = "your-api-key"
BASE_URL = "http://localhost:8000"

response = requests.post(
    f"{BASE_URL}/api/v1/chat",
    headers={"X-API-Key": API_KEY},
    json={"text": "Hello!"}
)

data = response.json()
print(data["text"])
print(f"Session: {data['session_id']}")
```

### Multi-turn Conversation

```python
import requests

API_KEY = "your-api-key"
BASE_URL = "http://localhost:8000"

# First message
response1 = requests.post(
    f"{BASE_URL}/api/v1/chat",
    headers={"X-API-Key": API_KEY},
    json={"text": "My name is John"}
)
session_id = response1.json()["session_id"]

# Continue conversation
response2 = requests.post(
    f"{BASE_URL}/api/v1/chat",
    headers={"X-API-Key": API_KEY},
    json={
        "text": "What's my name?",
        "session_id": session_id
    }
)

print(response2.json()["text"])
```

### With Audio Output

```python
import requests
import base64

response = requests.post(
    "http://localhost:8000/api/v1/chat",
    headers={"X-API-Key": "your-api-key"},
    json={
        "text": "Say hello",
        "return_audio": True
    }
)

data = response.json()
if data["audio"]:
    audio_bytes = base64.b64decode(data["audio"])
    with open("response.mp3", "wb") as f:
        f.write(audio_bytes)
```

### Custom Parameters

```python
response = requests.post(
    "http://localhost:8000/api/v1/chat",
    headers={"X-API-Key": "your-api-key"},
    json={
        "text": "Be creative!",
        "temperature": 0.9,  # More creative (0-1)
        "max_tokens": 200    # Shorter responses
    }
)
```

---

## Response Codes & Errors

### 200 OK
Success - Request processed successfully

### 400 Bad Request
Invalid input format or missing required fields

Example response:
```json
{
  "detail": "Invalid input"
}
```

### 401 Unauthorized
Invalid or missing API key

```json
{
  "detail": "Invalid API Key"
}
```

### 422 Unprocessable Entity
Validation error - Fields don't meet requirements

Example:
```json
{
  "detail": [
    {
      "loc": ["body", "temperature"],
      "msg": "ensure this value is less than or equal to 1",
      "type": "value_error.number.not_le"
    }
  ]
}
```

### 500 Internal Server Error
Server-side error

```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

Current implementation does not enforce rate limits. For production:

- Consider implementing rate limiting per API key
- Monitor usage patterns
- Set quotas based on subscription tier

---

## Timeout

- Default request timeout: 30 seconds
- Adjust in client-side configuration as needed

---

## Best Practices

### ✅ Do

- Use connection pooling for multiple requests
- Cache session IDs for conversation continuity
- Handle both successful and error responses
- Include meaningful user IDs in metadata
- Use appropriate temperature settings for use case
- Rotate API keys regularly

### ❌ Don't

- Hardcode API keys in code (use environment variables)
- Make synchronous calls in tight loops (use async)
- Assume responses are always instant
- Ignore error responses
- Use very low max_tokens for complex queries
- Share API keys across environments

---

## Swagger/OpenAPI

The API provides full OpenAPI 3.0 documentation:

- **Swagger UI**: Interactive endpoint testing
  - Click "Try it out" on any endpoint
  - Fill in parameters
  - Click "Execute"
  - See formatted responses

- **OpenAPI JSON**: Raw specification
  - Available at `/openapi.json`
  - Can be imported into tools like Postman

---

## SDK & Client Libraries

### Python Client

```python
from procharacters import Client

client = Client(api_key="your-key")

# Start conversation
response = client.chat("Hello!")
print(response.text)
print(response.session_id)

# Continue conversation
response = client.chat(
    "How are you?",
    session_id=response.session_id
)
```

(SDK available at: [coming soon])

---

## Webhooks & Callbacks

Currently not supported. Feature planned for future releases.

---

## Versioning

API version is included in URL path: `/api/v1/`

Major version increments indicate breaking changes. Minor versions are backwards compatible.

---

## Support & Troubleshooting

### Common Issues

**"Invalid API Key"**
- Verify `X-API-Key` header is included
- Check key is correct
- Ensure key is active

**"Model not loaded"**
- Wait for LLM to initialize
- Check `model_loaded` field in health endpoint
- Verify OpenAI API key is configured

**"Request timeout"**
- Reduce `max_tokens` 
- Check network connectivity
- Verify LLM service is responding

**"Audio returns null"**
- ElevenLabs API key may not be configured
- Check `return_audio` is set to `true`
- Verify TTS service is working

### Getting Help

1. Check this documentation
2. Review error messages
3. Check logs with `LOG_LEVEL=DEBUG`
4. Review CI/CD documentation
5. File an issue on GitHub

---

## License

ProCharacters API - Proprietary
