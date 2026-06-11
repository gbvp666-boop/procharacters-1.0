# Deployment Guide

## Overview

ProCharacters API is a production-ready FastAPI application with conversation memory and LLM integration. This guide covers setup, configuration, and deployment options.

## Prerequisites

- Python 3.9+
- pip or poetry for package management
- API keys for:
  - OpenAI (for LLM and STT)
  - ElevenLabs (optional, for TTS)
- Redis (optional, for distributed session management)

## Local Development

### 1. Clone and Setup

```bash
git clone https://github.com/gbvp666-boop/procharacters-1.0.git
cd procharacters-1.0

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example configuration
cp .env.example .env

# Edit .env with your API keys
# Required:
#   - OPENAI_API_KEY: Get from https://platform.openai.com/api-keys
# Optional:
#   - ELEVENLABS_API_KEY: Get from https://www.elevenlabs.io
#   - REDIS_URL: For distributed sessions
```

### 3. Run API

```bash
# Development (with auto-reload)
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# For production (see below)
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

API will be available at: `http://localhost:8000`

### 4. Verify Setup

```bash
# Check health endpoint
curl -H "X-API-Key: dev-api-key-here" http://localhost:8000/health

# Try a chat request
curl -X POST http://localhost:8000/chat \
  -H "X-API-Key: dev-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello!"}'
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=services --cov=api

# Using test runner script
./run_tests.sh
```

## Production Deployment

### Docker

#### Build Image

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', headers={'X-API-Key': 'health-check'})"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

Build and run:

```bash
# Build image
docker build -t procharacters:1.0 .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=sk-... \
  -e API_KEY_SECRET=your-secret-key \
  -e DEBUG=false \
  procharacters:1.0
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY}
      - API_KEY_SECRET=${API_KEY_SECRET}
      - REDIS_URL=redis://redis:6379
      - USE_REDIS=true
      - DEBUG=false
    depends_on:
      - redis
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

volumes:
  redis_data:
```

Run with Docker Compose:

```bash
# Create .env file with required variables
cp .env.example .env

# Start services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### Cloud Platforms

#### Heroku

```bash
# Create app
heroku create procharacters-api

# Set environment variables
heroku config:set OPENAI_API_KEY=sk-...
heroku config:set API_KEY_SECRET=your-secret-key
heroku config:set DEBUG=false

# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port $PORT" > Procfile

# Deploy
git push heroku main
```

#### AWS (Elastic Beanstalk)

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.11 procharacters

# Create environment
eb create procharacters-env

# Set environment variables
eb setenv \
  OPENAI_API_KEY=sk-... \
  API_KEY_SECRET=your-secret-key \
  DEBUG=false

# Deploy
eb deploy
```

#### Google Cloud Run

```bash
# Build image
gcloud builds submit --tag gcr.io/PROJECT_ID/procharacters

# Deploy
gcloud run deploy procharacters \
  --image gcr.io/PROJECT_ID/procharacters \
  --platform managed \
  --region us-central1 \
  --set-env-vars="OPENAI_API_KEY=sk-..."
```

## Production Configuration

For production environments, ensure:

### Environment Variables

```env
# Security
API_KEY_SECRET=<strong-random-value>
DEBUG=false

# API Keys
OPENAI_API_KEY=sk-<your-key>
ELEVENLABS_API_KEY=<your-key>

# Session Management
USE_REDIS=true
REDIS_URL=redis://redis-host:6379/0

# Performance
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1000
SESSION_TIMEOUT=1800

# Logging
LOG_LEVEL=INFO
```

### Security Best Practices

1. **API Keys**: Never commit API keys to version control
   - Use environment variables or secret management services
   - Rotate keys regularly

2. **API Authentication**: 
   - Use strong, random API key secrets
   - Consider implementing rate limiting
   - Use HTTPS in production

3. **CORS Configuration**:
   - Restrict to specific domains in production
   - See `main.py` for CORS settings

4. **Logging and Monitoring**:
   - Monitor error logs for suspicious activity
   - Set up alerts for failed authentication attempts

### Scaling

For high-traffic deployments:

1. **Use Redis** for distributed session management:
   ```env
   USE_REDIS=true
   REDIS_URL=redis://redis-cluster:6379
   ```

2. **Multiple Worker Processes**:
   ```bash
   uvicorn main:app --workers 4
   ```

3. **Load Balancing**: Deploy behind a load balancer (Nginx, AWS ALB, etc.)

4. **Database**: Consider using a persistent database instead of Redis for sessions

## Monitoring and Logs

### Health Checks

```bash
# Basic health check
curl -H "X-API-Key: $API_KEY" http://localhost:8000/health

# Expected response
{
  "status": "healthy",
  "version": "1.0.0",
  "model_loaded": true
}
```

### Logs

Logs are output to stdout/stderr. Configure with `LOG_LEVEL` environment variable:

```env
LOG_LEVEL=DEBUG  # For development
LOG_LEVEL=INFO   # For production
```

### Key Metrics to Monitor

- API response times
- Error rates
- Memory usage
- Token usage (OpenAI costs)
- Session count
- Failed authentication attempts

## Troubleshooting

### Common Issues

**Issue**: "OPENAI_API_KEY not found"
- **Solution**: Ensure `.env` file exists and `OPENAI_API_KEY` is set
- Mock responses will be used if key is missing

**Issue**: Redis connection errors
- **Solution**: Ensure Redis is running and `REDIS_URL` is correct
- Check: `redis-cli ping` should return PONG

**Issue**: High memory usage
- **Solution**: Reduce `MAX_MESSAGES_PER_SESSION` or `SESSION_TIMEOUT`
- Use Redis for distributed session storage

**Issue**: Slow responses
- **Solution**: Check `LLM_MAX_TOKENS` setting
- Monitor OpenAI API status
- Consider using a faster LLM model

## Support

For issues and support:
- Check logs: `tail -f /var/log/procharacters.log`
- Review error responses for detailed messages
- Contact support team

## Version Management

When deploying new versions:

1. Update version in `core/schemas.py` (HealthCheck model)
2. Create git tag: `git tag v1.0.1`
3. Build new image: `docker build -t procharacters:1.0.1 .`
4. Deploy with proper rollback strategy

## Rollback

If deployment fails:

```bash
# Docker: Use previous image
docker run -p 8000:8000 procharacters:1.0.0

# Heroku: Revert to previous release
heroku releases:rollback

# Kubernetes: Rollout previous version
kubectl rollout undo deployment/procharacters
```
