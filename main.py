"""Main FastAPI application entry point."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from api.v1.endpoints import chat, health
from config import settings

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ProCharacters API",
    description="""
AI-powered chat API with conversation memory and multi-modal support.

## Key Features

- **Conversational AI**: Powered by OpenAI GPT models
- **Session Memory**: Automatic conversation history management
- **Multi-turn Support**: Continue conversations across multiple requests
- **LLM Customization**: Adjustable temperature and token limits
- **Audio Support**: Optional text-to-speech responses
- **Context Awareness**: Maintains conversation context automatically

## Authentication

All endpoints require an API key in the `X-API-Key` header:

```
curl -X GET "http://localhost:8000/api/v1/health" \
  -H "X-API-Key: your-api-key-here"
```

## API Documentation

- **Swagger UI**: `/docs` - Interactive endpoint testing
- **ReDoc**: `/redoc` - Alternative documentation view
- **OpenAPI JSON**: `/openapi.json` - Raw OpenAPI specification

## Example Usage

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/chat",
    headers={"X-API-Key": "your-api-key"},
    json={"text": "Hello!"}
)

data = response.json()
print(data["text"])  # Print response
print(data["session_id"])  # Save for next message
```

## Status Codes

- `200 OK` - Successful request
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Missing or invalid API key
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

See [API.md](API.md) for comprehensive documentation.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "Chat",
            "description": "Chat endpoints for sending messages and getting responses"
        },
        {
            "name": "System",
            "description": "System endpoints for health checks and API status"
        }
    ]
)

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["https://procharacters.cloud", "https://www.procharacters.cloud"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers with API v1 prefix
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(health.router, prefix="/api/v1/health", tags=["health"])

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - returns API info."""
    return {
        "name": "ProCharacters API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }

# Error handler for general exceptions
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting ProCharacters API...")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"LLM Provider: {settings.LLM_PROVIDER}")
    logger.info(f"TTS Provider: {settings.TTS_PROVIDER}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
