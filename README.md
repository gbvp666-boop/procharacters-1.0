# ProCharacters 1.0

A production-ready FastAPI-based chat API with conversation memory, multi-modal support, and LLM integration.

## Features

- **Conversation Memory**: Session-based memory management with Redis support
- **LLM Integration**: OpenAI GPT integration with context-aware responses
- **Speech Support**: 
  - STT (Speech-to-Text) via OpenAI Whisper
  - TTS (Text-to-Speech) via ElevenLabs
- **Session Management**: Automatic session creation and lifecycle management
- **API Key Authentication**: Secure endpoint protection
- **Multi-turn Conversations**: Full conversation history support

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example configuration and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your actual API keys:
- `OPENAI_API_KEY` - Get from https://platform.openai.com/api-keys
- `ELEVENLABS_API_KEY` - Get from https://www.elevenlabs.io (optional for TTS)

### 3. Run the API

```bash
# Development
uvicorn api.v1.endpoints.chat:router --reload

# Or with your main app file (if you have one)
python -m uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### 4. Run Tests

```bash
./run_tests.sh
```

Or directly with pytest:

```bash
pytest tests/ -v
```

## API Usage

### Create a Chat Session

**Endpoint:** `POST /chat`

**Headers:**
```
X-API-Key: your-api-key-here
```

**Request (JSON):**
```json
{
  "text": "Hello! How are you?",
  "return_audio": false,
  "temperature": 0.7,
  "max_tokens": 500
}
```

**Response:**
```json
{
  "text": "Hello! I'm doing great. How can I help you today?",
  "audio": null,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message_count": 1,
  "input_text": "Hello! How are you?"
}
```

### Continue Conversation

Use the `session_id` from the previous response to maintain conversation context:

```json
{
  "text": "Tell me a joke",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "return_audio": false
}
```

### With Audio Input

Use form-data to send audio:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "X-API-Key: your-api-key" \
  -F "audio=@audio.wav" \
  -F "session_id=550e8400-e29b-41d4-a716-446655440000" \
  -F "return_audio=true"
```

## Project Structure

```
procharacters-1.0/
├── api/
│   ├── v1/
│   │   └── endpoints/
│   │       ├── chat.py         # Chat endpoint
│   │       └── health.py       # Health check endpoint
│   └── dependencies.py         # API dependencies (auth, etc)
├── core/
│   └── schemas.py              # Pydantic models
├── services/
│   ├── chat.py                 # Chat processing logic
│   ├── llm.py                  # LLM integration (OpenAI)
│   ├── stt.py                  # Speech-to-text
│   ├── tts.py                  # Text-to-speech
│   └── memory/
│       ├── manager.py          # Session management
│       └── storage.py          # Memory storage (Redis/in-memory)
├── tests/
│   ├── conftest.py             # Test configuration
│   └── test_api.py             # API tests
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env.example                # Environment configuration template
└── run_tests.sh                # Test runner script
```

## Configuration

All configuration is managed through environment variables in `.env`:

### Essential Configuration

- **API_KEY_SECRET**: Secret key for API authentication
- **OPENAI_API_KEY**: OpenAI API key for LLM and STT
- **ELEVENLABS_API_KEY**: ElevenLabs API key for TTS (optional)

### Optional Configuration

- **LLM_PROVIDER**: LLM provider (default: openai)
- **LLM_TEMPERATURE**: Temperature for LLM responses (0-1, default: 0.7)
- **STT_PROVIDER**: STT provider (default: openai)
- **TTS_PROVIDER**: TTS provider (default: elevenlabs)
- **SESSION_TIMEOUT**: Session timeout in seconds (default: 1800)
- **USE_REDIS**: Enable Redis for distributed sessions (default: false)

## Development

### Running Tests

```bash
pytest tests/ -v --cov=services --cov=api
```

### Monitoring

Check the health endpoint:

```bash
curl http://localhost:8000/health
```

### Debugging

Set `DEBUG=true` in `.env` for additional logging.

## Deployment

### Docker

A Dockerfile should be created for containerized deployment:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

In production, ensure these are set:
- All API keys (OPENAI_API_KEY, ELEVENLABS_API_KEY)
- API_KEY_SECRET (strong random value)
- USE_REDIS=true with REDIS_URL configured
- DEBUG=false
- LOG_LEVEL=INFO

## Troubleshooting

### "API key not configured" errors
- Ensure `.env` file exists with `OPENAI_API_KEY` set
- Mock responses will be used if keys are missing

### Session not found
- Sessions expire after 30 minutes (configurable)
- Create a new session if needed

### Audio not working
- Ensure audio files are in supported formats (WAV, MP3, etc)
- For TTS, ELEVENLABS_API_KEY must be configured

## License

Proprietary - ProCharacters Cloud
