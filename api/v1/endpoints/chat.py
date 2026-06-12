import os
from typing import Optional

from fastapi import (
    APIRouter,
    Body,
    Depends,
    File,
    Form,
    HTTPException,
    Response,
    UploadFile,
)

from api.dependencies import get_api_key
from core.schemas import ChatRequest, ChatResponse
from services.chat import process_chat
from services.memory.manager import SessionManager
from services.memory.storage import MemoryStorage

router = APIRouter()

# Initialize memory services
memory_storage = MemoryStorage(
    redis_url=os.getenv("REDIS_URL"),
    use_redis=os.getenv("USE_REDIS", "true").lower() == "true",
)
session_manager = SessionManager(storage=memory_storage)


@router.post(
    "",
    response_model=ChatResponse,
    tags=["Chat"],
    summary="Send a message and get a response",
    description="""Send a message to the AI and receive a response.

Features:
- Supports text input with optional audio output
- Multi-turn conversations with automatic session management
- Customizable LLM parameters (temperature, max_tokens)
- Context-aware responses with conversation history
""",
    responses={
        200: {
            "description": "Successful response with generated text and session info",
        },
        401: {"description": "Invalid API key - provide X-API-Key header"},
        422: {"description": "Validation error in request"},
    },
)
async def chat_endpoint(
    request: Optional[ChatRequest] = Body(None),
    text: Optional[str] = Form(None),
    audio: Optional[UploadFile] = File(None),
    session_id: Optional[str] = Form(None),
    return_audio: Optional[bool] = Form(False),
    api_key: str = Depends(get_api_key),
    response: Response = None,
):
    """
    Chat endpoint with conversation memory support.

    Supports both JSON and form-data inputs.
    Automatically creates sessions or retrieves existing ones.
    Maintains conversation history and context.
    """
    try:
        # Enforce per-API-key rate limiting
        allowed, remaining, reset = await memory_storage.check_rate_limit(api_key)
        # Set remaining header when available
        try:
            if response is not None:
                response.headers["X-RateLimit-Remaining"] = str(remaining)
        except Exception:
            pass

        if not allowed:
            # Inform client when they can retry
            headers = {}
            if reset:
                headers["Retry-After"] = str(reset)
            raise HTTPException(
                status_code=429, detail="Rate limit exceeded.", headers=headers
            )

        # Merge JSON and form-data inputs
        if request is None:
            request = ChatRequest(
                text=text, return_audio=return_audio, session_id=session_id
            )
        elif session_id:
            request.session_id = session_id

        # Create or retrieve session
        if request.session_id:
            # Validate existing session
            existing_context = await session_manager.get_session(request.session_id)
            if not existing_context:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid or expired session ID: {request.session_id}",
                )
            current_session_id = request.session_id
        else:
            # Create new session
            current_session_id = await session_manager.create_session()

        # Store user message in memory
        if request.text:
            await session_manager.add_user_message(current_session_id, request.text)

        # Get conversation context for LLM
        conversation_history = await session_manager.get_context_for_llm(
            current_session_id
        )

        # Process chat with context (returns tuple of text and optional audio)
        response_text, audio_data = await process_chat(
            request=request, audio=audio, context=conversation_history
        )

        # Store assistant response in memory
        await session_manager.add_assistant_message(current_session_id, response_text)

        # Update session stats
        updated_stats = await session_manager.get_session_stats(current_session_id)

        # Build response
        return ChatResponse(
            text=response_text,
            audio=audio_data,
            input_text=request.text,
            context=request.context,
            session_id=current_session_id,
            message_count=updated_stats["message_count"] if updated_stats else 0,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing request: {str(e)}"
        )


@router.get("/sessions/{session_id}")
async def get_session_info(session_id: str, api_key: str = Depends(get_api_key)):
    """Get information about a specific session."""
    try:
        stats = await session_manager.get_session_stats(session_id)
        if not stats:
            raise HTTPException(
                status_code=404, detail=f"Session not found: {session_id}"
            )
        return stats
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error retrieving session: {str(e)}"
        )


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, api_key: str = Depends(get_api_key)):
    """Delete a session and clear its conversation history."""
    try:
        success = await session_manager.end_session(session_id)
        if not success:
            raise HTTPException(
                status_code=404, detail=f"Session not found: {session_id}"
            )
        return {"message": f"Session {session_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting session: {str(e)}")


@router.post("/cleanup")
async def cleanup_expired_sessions(api_key: str = Depends(get_api_key)):
    """Cleanup expired sessions."""
    try:
        count = await session_manager.cleanup_expired_sessions()
        return {"cleaned_up": count, "message": f"Cleaned up {count} expired sessions"}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error cleaning up sessions: {str(e)}"
        )
