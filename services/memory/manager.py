import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from core.schemas import ConversationContext, Message
from .storage import MemoryStorage

class SessionManager:
    """Manages conversation sessions with lifecycle and context management."""
    
    def __init__(self, storage: MemoryStorage, 
                 session_timeout: int = 1800,  # 30 minutes
                 max_context_tokens: int = 4000,
                 max_messages: int = 50):
        self.storage = storage
        self.session_timeout = session_timeout
        self.max_context_tokens = max_context_tokens
        self.max_messages = max_messages
        self.active_sessions: Dict[str, ConversationContext] = {}
    
    async def create_session(self, user_id: Optional[str] = None) -> str:
        """Create a new conversation session."""
        session_id = str(uuid.uuid4())
        context = ConversationContext(
            session_id=session_id,
            user_id=user_id,
            context_window=self.max_context_tokens
        )
        
        await self.storage.save_context(context)
        self.active_sessions[session_id] = context
        return session_id
    
    async def get_session(self, session_id: str) -> Optional[ConversationContext]:
        """Retrieve a session with timeout checking."""
        # Check active sessions first
        if session_id in self.active_sessions:
            context = self.active_sessions[session_id]
            
            # Check for timeout
            elapsed = (datetime.utcnow() - context.last_active).total_seconds()
            if elapsed > self.session_timeout:
                await self.end_session(session_id)
                return None
            
            # Update last active time
            context.last_active = datetime.utcnow()
            return context
        
        # Try to load from storage
        context = await self.storage.get_context(session_id)
        if context:
            # Check timeout on retrieved context
            elapsed = (datetime.utcnow() - context.last_active).total_seconds()
            if elapsed > self.session_timeout:
                await self.storage.delete_context(session_id)
                return None
            
            context.last_active = datetime.utcnow()
            self.active_sessions[session_id] = context
            return context
        
        return None
    
    async def add_user_message(self, session_id: str, content: str) -> bool:
        """Add a user message to the session."""
        context = await self.get_session(session_id)
        if not context:
            return False
        
        message = Message(role="user", content=content)
        context.conversation_history.append(message)
        context.last_active = datetime.utcnow()
        
        # Manage context window
        await self._manage_context(context)
        
        # Save to storage
        return await self.storage.save_context(context)
    
    async def add_assistant_message(self, session_id: str, content: str) -> bool:
        """Add an assistant message to the session."""
        context = await self.get_session(session_id)
        if not context:
            return False
        
        message = Message(role="assistant", content=content)
        context.conversation_history.append(message)
        context.last_active = datetime.utcnow()
        
        # Manage context window
        await self._manage_context(context)
        
        # Save to storage
        return await self.storage.save_context(context)
    
    async def get_context_for_llm(self, session_id: str) -> Optional[List[Dict[str, str]]]:
        """Get conversation history formatted for LLM."""
        context = await self.get_session(session_id)
        if not context:
            return None
        
        return [
            {"role": msg.role, "content": msg.content}
            for msg in context.conversation_history
        ]
    
    async def _manage_context(self, context: ConversationContext) -> None:
        """Manage context window by trimming or summarizing if needed."""
        # Check message count limit
        if len(context.conversation_history) > self.max_messages:
            # Remove oldest messages, keeping recent ones
            context.conversation_history = context.conversation_history[-self.max_messages:]
        
        # Estimate tokens
        estimated_tokens = self._estimate_tokens(context.conversation_history)
        
        # If exceeding context window, trim older messages
        if estimated_tokens > self.max_context_tokens:
            # Keep the most recent messages within token limit
            context.conversation_history = await self._trim_to_context_window(
                context.conversation_history,
                self.max_context_tokens
            )
    
    async def _trim_to_context_window(self, messages: List[Message], 
                                     max_tokens: int) -> List[Message]:
        """Trim conversation history to fit within token window."""
        if not messages:
            return messages
        
        # Start from the end and work backwards
        trimmed = []
        current_tokens = 0
        
        for msg in reversed(messages):
            msg_tokens = len(msg.content.split()) * 1.3  # Rough estimate
            if current_tokens + msg_tokens <= max_tokens:
                trimmed.append(msg)
                current_tokens += msg_tokens
            else:
                break
        
        return list(reversed(trimmed))
    
    def _estimate_tokens(self, messages: List[Message]) -> int:
        """Estimate token count for messages."""
        total_chars = sum(len(msg.content) for msg in messages)
        return int(total_chars / 4)  # Rough approximation: 1 token ≈ 4 chars
    
    async def end_session(self, session_id: str) -> bool:
        """End a session and clean up."""
        try:
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
            
            await self.storage.delete_context(session_id)
            return True
        except Exception as e:
            print(f"Error ending session: {e}")
            return False
    
    async def cleanup_expired_sessions(self) -> int:
        """Clean up expired active sessions."""
        current_time = datetime.utcnow()
        expired_sessions = []
        
        for sid, context in self.active_sessions.items():
            elapsed = (current_time - context.last_active).total_seconds()
            if elapsed > self.session_timeout:
                expired_sessions.append(sid)
        
        for sid in expired_sessions:
            await self.end_session(sid)
        
        return len(expired_sessions)
    
    async def get_session_stats(self, session_id: str) -> Optional[Dict]:
        """Get statistics about a session."""
        context = await self.get_session(session_id)
        if not context:
            return None
        
        return {
            "session_id": context.session_id,
            "user_id": context.user_id,
            "created_at": context.created_at.isoformat(),
            "last_active": context.last_active.isoformat(),
            "message_count": len(context.conversation_history),
            "estimated_tokens": self._estimate_tokens(context.conversation_history),
            "max_tokens": context.context_window
        }
