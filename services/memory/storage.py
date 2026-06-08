import redis
import json
from typing import Optional, List
from datetime import datetime, timedelta
from core.schemas import ConversationContext, Message, SessionMetadata
import uuid

class MemoryStorage:
    """Handles conversation memory storage with Redis and fallback support."""
    
    def __init__(self, redis_url: Optional[str] = None, use_redis: bool = True):
        self.use_redis = use_redis
        self.redis_client = None
        self.in_memory_store = {}  # Fallback storage
        self.ttl = 1800  # 30 minutes default
        
        if use_redis and redis_url:
            try:
                self.redis_client = redis.from_url(redis_url)
                self.redis_client.ping()
            except Exception as e:
                print(f"Redis connection failed: {e}. Falling back to in-memory storage.")
                self.use_redis = False
    
    async def save_context(self, context: ConversationContext) -> bool:
        """Save conversation context to storage."""
        try:
            key = f"session:{context.session_id}"
            data = context.model_dump_json()
            
            if self.use_redis and self.redis_client:
                self.redis_client.setex(key, self.ttl, data)
            else:
                self.in_memory_store[key] = {
                    "data": data,
                    "expires_at": datetime.utcnow() + timedelta(seconds=self.ttl)
                }
            return True
        except Exception as e:
            print(f"Error saving context: {e}")
            return False
    
    async def get_context(self, session_id: str) -> Optional[ConversationContext]:
        """Retrieve conversation context from storage."""
        try:
            key = f"session:{session_id}"
            
            if self.use_redis and self.redis_client:
                data = self.redis_client.get(key)
                if data:
                    return ConversationContext.model_validate_json(data)
            else:
                if key in self.in_memory_store:
                    item = self.in_memory_store[key]
                    if datetime.utcnow() < item["expires_at"]:
                        return ConversationContext.model_validate_json(item["data"])
                    else:
                        del self.in_memory_store[key]
            
            return None
        except Exception as e:
            print(f"Error retrieving context: {e}")
            return None
    
    async def add_message(self, session_id: str, message: Message) -> bool:
        """Add a message to existing conversation context."""
        try:
            context = await self.get_context(session_id)
            if context:
                context.conversation_history.append(message)
                context.last_active = datetime.utcnow()
                await self.save_context(context)
                return True
            return False
        except Exception as e:
            print(f"Error adding message: {e}")
            return False
    
    async def delete_context(self, session_id: str) -> bool:
        """Delete conversation context."""
        try:
            key = f"session:{session_id}"
            
            if self.use_redis and self.redis_client:
                self.redis_client.delete(key)
            else:
                if key in self.in_memory_store:
                    del self.in_memory_store[key]
            
            return True
        except Exception as e:
            print(f"Error deleting context: {e}")
            return False
    
    async def get_session_metadata(self, session_id: str) -> Optional[SessionMetadata]:
        """Get session metadata."""
        try:
            context = await self.get_context(session_id)
            if context:
                return SessionMetadata(
                    session_id=context.session_id,
                    user_id=context.user_id,
                    created_at=context.created_at,
                    last_active=context.last_active,
                    message_count=len(context.conversation_history),
                    estimated_tokens=self._estimate_tokens(context)
                )
            return None
        except Exception as e:
            print(f"Error getting session metadata: {e}")
            return None
    
    def _estimate_tokens(self, context: ConversationContext) -> int:
        """Rough estimate of tokens used in conversation."""
        total_chars = sum(len(msg.content) for msg in context.conversation_history)
        return int(total_chars / 4)  # Rough approximation: 1 token ≈ 4 chars
    
    async def cleanup_expired(self) -> int:
        """Clean up expired sessions (in-memory only)."""
        if not self.use_redis:
            expired_keys = [
                key for key, item in self.in_memory_store.items()
                if datetime.utcnow() >= item["expires_at"]
            ]
            for key in expired_keys:
                del self.in_memory_store[key]
            return len(expired_keys)
        return 0
