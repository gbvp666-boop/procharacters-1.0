import logging
from typing import Optional, List, Dict, Tuple
from core.schemas import ChatRequest
from .llm import get_llm_service
from .stt import get_stt_service
from .tts import get_tts_service

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a friendly and helpful AI assistant called ProCharacter. 
You engage in natural, conversational dialogue and provide helpful, thoughtful responses.
Keep your responses concise but engaging, typically 1-3 sentences unless more detail is requested."""


async def process_chat(
    request: ChatRequest,
    audio=None,
    context: Optional[List[Dict[str, str]]] = None
) -> Tuple[str, Optional[str]]:
    """
    Process chat request with conversation context.
    
    Args:
        request: ChatRequest object containing text and configuration
        audio: Optional audio file for STT processing
        context: Optional conversation history for context-aware response
    
    Returns:
        Tuple of (response_text, audio_base64 or None)
    """
    try:
        # Get input text from audio or request
        input_text = request.text
        
        # Process audio for STT if provided
        if audio:
            stt_service = await get_stt_service()
            input_text = await stt_service.transcribe(audio)
            logger.info(f"Transcribed audio to: {input_text[:100]}...")
        
        if not input_text or not input_text.strip():
            return "Please provide some text or audio input.", None
        
        # Prepare LLM input with context
        llm_messages = []
        
        # Add conversation history if available
        if context:
            llm_messages.extend(context)
        
        # Add current message
        llm_messages.append({
            "role": "user",
            "content": input_text
        })
        
        # Get response from LLM service with context
        llm_service = await get_llm_service()
        response_text = await llm_service.generate_response(
            messages=llm_messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            system_prompt=SYSTEM_PROMPT
        )
        
        # Generate audio if requested
        audio_data = None
        if request.return_audio:
            tts_service = await get_tts_service()
            audio_data = await tts_service.synthesize(response_text)
            if audio_data:
                logger.info("Generated audio response")
        
        return response_text, audio_data
    
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        raise Exception(f"Error processing chat: {str(e)}")
