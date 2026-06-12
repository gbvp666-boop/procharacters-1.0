# Getting Started

This guide will help you set up and run the ProCharacters API locally.

## Prerequisites

- Python 3.9 or higher
- pip or poetry
- API keys:
  - [OpenAI API Key](https://platform.openai.com/api-keys) (required for LLM and STT)
  - [ElevenLabs API Key](https://www.elevenlabs.io) (optional, for audio responses)

## Quick Setup (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Create Configuration File

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
OPENAI_API_KEY=sk-your-actual-key-here
API_KEY_SECRET=your-secret-api-key
```

Optional: Add ElevenLabs key for audio responses:

```env
ELEVENLABS_API_KEY=your-elevenlabs-key
```

### 3. Run the API

```bash
python main.py
```

The API will start at `http://localhost:8000`

### 4. Test the API

Open a new terminal:

```bash
# Test health endpoint
curl -H "X-API-Key: your-secret-api-key" http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "X-API-Key: your-secret-api-key" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello!"}'
```

## Using Docker

### Quick Docker Setup

```bash
# Build image
docker build -t procharacters .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=sk-your-key \
  -e API_KEY_SECRET=your-secret \
  procharacters
```

### Docker Compose Setup

```bash
# Create .env file with your keys
cp .env.example .env
# Edit .env with your API keys

# Start services (API + Redis)
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## Development

### Install Dev Dependencies

```bash
pip install -r requirements.txt
```

### Run Tests

```bash
pytest tests/ -v
```

Or use the test script:

```bash
./run_tests.sh
```

### Code Structure

```
procharacters-1.0/
├── main.py                     # FastAPI app entry point
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── api/
│   ├── dependencies.py         # Auth and dependencies
│   └── v1/endpoints/
│       ├── chat.py            # Chat endpoint
│       └── health.py          # Health check
├── services/
│   ├── chat.py                # Chat business logic
│   ├── llm.py                 # LLM integration (OpenAI)
│   ├── stt.py                 # Speech-to-text
│   ├── tts.py                 # Text-to-speech
│   └── memory/
│       ├── manager.py         # Session management
│       └── storage.py         # Memory storage
├── core/
│   └── schemas.py             # Pydantic models
└── tests/
    ├── conftest.py
    └── test_api.py
```

## API Endpoints

### Chat Endpoint

`POST /chat`

Create a new chat or continue a conversation.

**Headers:**
```
X-API-Key: your-secret-api-key
Content-Type: application/json
```

**Request:**
```json
{
  "text": "Hello, how are you?",
  "return_audio": false,
  "temperature": 0.7,
  "max_tokens": 500
}
```

**Response:**
```json
{
  "text": "Hello! I'm doing great. How can I help?",
  "audio": null,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message_count": 1,
  "input_text": "Hello, how are you?"
}
```

### Continue Conversation

Use the `session_id` from the previous response:

```json
{
  "text": "Tell me a joke",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Health Check

`GET /health`

**Headers:**
```
X-API-Key: your-secret-api-key
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "model_loaded": true
}
```

## Environment Variables

### Required
- `OPENAI_API_KEY`: OpenAI API key for LLM and STT
- `API_KEY_SECRET`: Secret key for API authentication

### Optional
- `ELEVENLABS_API_KEY`: For text-to-speech audio responses
- `REDIS_URL`: Redis connection URL for distributed sessions
- `DEBUG`: Set to `true` for development mode
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

See `.env.example` for all available options.

## Troubleshooting

### Import Errors

If you get import errors like `ModuleNotFoundError`:

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### API Key Errors

If you get "Invalid API Key" errors:

1. Check that `X-API-Key` header matches `API_KEY_SECRET` in `.env`
2. Verify the header name is exactly `X-API-Key` (case-sensitive)

### OpenAI Integration Issues

If LLM responses return mock messages:

1. Verify `OPENAI_API_KEY` is set in `.env`
2. Check that the key is valid on OpenAI dashboard
3. Ensure you have API credits/quota available

## Next Steps

- Read the [README.md](README.md) for detailed usage
- Read the [DEPLOYMENT.md](DEPLOYMENT.md) for production setup
-- Check out the [API documentation](/docs) at `/docs` when running locally

## Getting Help

- Check the logs: Look for error messages in the console
- Review API documentation: `http://localhost:8000/docs` (Swagger UI)
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for deployment troubleshooting
