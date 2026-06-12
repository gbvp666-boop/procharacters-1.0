import os
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

import redis

from core.schemas import ConversationContext, Message, SessionMetadata


class MemoryStorage:
    """Handles conversation memory storage with Redis and fallback support."""

    def __init__(self, redis_url: Optional[str] = None, use_redis: bool = True):
        self.use_redis = use_redis
        self.redis_client = None
        self.in_memory_store = {}  # Fallback storage
        self._rate_counters = {}
        self.ttl = 1800  # 30 minutes default

        if use_redis and redis_url:
            try:
                self.redis_client = redis.from_url(redis_url)
                self.redis_client.ping()
            except Exception as e:
                print(
                    f"Redis connection failed: {e}. Falling back to in-memory storage."
                )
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
                    "expires_at": datetime.now(timezone.utc)
                    + timedelta(seconds=self.ttl),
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
                    if datetime.now(timezone.utc) < item["expires_at"]:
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
                context.last_active = datetime.now(timezone.utc)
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
                    estimated_tokens=self._estimate_tokens(context),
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
                key
                for key, item in self.in_memory_store.items()
                if datetime.now(timezone.utc) >= item["expires_at"]
            ]
            for key in expired_keys:
                del self.in_memory_store[key]
            return len(expired_keys)
        return 0

    async def check_rate_limit(
        self, api_key: str, limit: Optional[int] = None, window: Optional[int] = None
    ) -> Tuple[bool, int, int]:
        """Check and increment a simple rate limit counter for an API key.

        Uses Redis when available, otherwise falls back to an in-memory counter.

        Returns a tuple: (allowed: bool, remaining: int)
        """
        try:
            limit = limit or int(os.getenv("RATE_LIMIT", "1000"))
            window = window or int(os.getenv("RATE_LIMIT_WINDOW", "60"))
            key = f"rate:{api_key}"

            if self.use_redis and self.redis_client:
                current = self.redis_client.incr(key)
                if current == 1:
                    # first increment, set expiry
                    self.redis_client.expire(key, window)
                ttl = self.redis_client.ttl(key) or window
                allowed = current <= limit
                remaining = max(0, limit - current)
                reset = int(ttl)
                return allowed, remaining, reset

            # In-memory fallback
            now = datetime.now(timezone.utc)
            entry = self._rate_counters.get(key)
            if not entry or now >= entry["expires_at"]:
                # reset counter
                expires_at = now + timedelta(seconds=window)
                self._rate_counters[key] = {
                    "count": 1,
                    "expires_at": expires_at,
                }
                return True, limit - 1, window

            # within window
            entry["count"] += 1
            allowed = entry["count"] <= limit
            remaining = max(0, limit - entry["count"])
            reset = int((entry["expires_at"] - now).total_seconds())
            return allowed, remaining, reset

        except Exception as e:
            # On error, allow the request but log silently
            print(f"Rate limit check error: {e}")
            return True, limit or 0, 0
