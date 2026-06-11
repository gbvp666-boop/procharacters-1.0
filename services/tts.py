"""Text-to-Speech (TTS) service."""

import logging
import base64
from typing import Optional
from config import settings

logger = logging.getLogger(__name__)


class TTSService:
    """Service for text-to-speech synthesis."""
    
    def __init__(self, provider: str = None, api_key: str = None, voice_id: str = None):
        self.provider = provider or settings.TTS_PROVIDER
        self.api_key = api_key or settings.ELEVENLABS_API_KEY
        self.voice_id = voice_id or settings.ELEVENLABS_VOICE_ID
        
        if not self.api_key and self.provider == "elevenlabs":
            logger.warning("ElevenLabs API key not configured. TTS will be disabled.")
        
        self._init_provider()
    
    def _init_provider(self):
        """Initialize the TTS provider."""
        if self.provider == "elevenlabs":
            try:
                import elevenlabs
                self.client = elevenlabs if self.api_key else None
            except ImportError:
                logger.warning("ElevenLabs package not installed. Install with: pip install elevenlabs")
                self.client = None
        else:
            logger.warning(f"Unknown TTS provider: {self.provider}. TTS not available.")
            self.client = None
    
    async def synthesize(self, text: str) -> Optional[str]:
        """Synthesize text to speech audio.
        
        Args:
            text: Text to synthesize
            
        Returns:
            Base64-encoded audio data, or None if unavailable
        """
        if not text:
            return None
        
        try:
            if self.provider == "elevenlabs" and self.client and self.api_key:
                try:
                    from elevenlabs.client import ElevenLabs
                    from elevenlabs import stream
                    
                    client = ElevenLabs(api_key=self.api_key)
                    
                    # Generate audio
                    audio = client.generate(
                        text=text,
                        voice=self.voice_id,
                        model="eleven_monolingual_v1"
                    )
                    
                    # Convert to base64
                    audio_bytes = b''.join(audio)
                    return base64.b64encode(audio_bytes).decode('utf-8')
                
                except Exception as e:
                    logger.error(f"Error generating audio with ElevenLabs: {str(e)}")
                    return None
            else:
                logger.debug("TTS not configured or provider not available")
                return None
        
        except Exception as e:
            logger.error(f"Unexpected error in TTS synthesis: {str(e)}")
            return None


_tts_service = None


async def get_tts_service() -> TTSService:
    """Get or create TTS service instance."""
    global _tts_service
    if _tts_service is None:
        _tts_service = TTSService()
    return _tts_service
