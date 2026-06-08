#!/bin/bash

# Set test environment variables
export API_KEY="test-api-key"
export OPENAI_API_KEY="test-openai-key"
export ELEVENLABS_API_KEY="test-elevenlabs-key"

# Run tests
pytest tests/ -v
