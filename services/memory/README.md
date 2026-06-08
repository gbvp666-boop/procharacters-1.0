# Memory Management System

This module handles conversation memory, session management, and context persistence for the ProCharacters API.

## Components

### storage.py
- **MemoryStorage**: Handles data persistence with Redis fallback
  - Context saving/retrieval
  - Message management
  - Session metadata tracking
  - TTL-based cleanup

### manager.py
- **SessionManager**: Manages conversation sessions
  - Session creation and lifecycle
  - Context window management
  - Token estimation and trimming
  - Session statistics

## Usage

```python
from services.memory.storage import MemoryStorage
from services.memory.manager import SessionManager

# Initialize storage
storage = MemoryStorage(redis_url="redis://localhost:6379")

# Initialize session manager
session_manager = SessionManager(storage=storage)

# Create a new session
session_id = await session_manager.create_session(user_id="user123")

# Add messages
await session_manager.add_user_message(session_id, "Hello!")
await session_manager.add_assistant_message(session_id, "Hi there!")

# Get context for LLM
messages = await session_manager.get_context_for_llm(session_id)
```

## Configuration

- **session_timeout**: 1800 seconds (30 minutes) default
- **max_context_tokens**: 4000 tokens default
- **max_messages**: 50 messages per session default
