"""Speech-to-Text (STT) service."""

import io
import logging

from config import settings

logger = logging.getLogger(__name__)


class STTService:
    """Service for speech-to-text transcription."""

    def __init__(self, provider: str = None, api_key: str = None):
        self.provider = provider or settings.STT_PROVIDER
        self.api_key = api_key or settings.OPENAI_API_KEY

        if not self.api_key and self.provider == "openai":
            logger.warning(
                "OpenAI API key not configured. STT will return mock transcription."
            )

        self._init_provider()

    def _init_provider(self):
        """Initialize the STT provider."""
        if self.provider == "openai":
            try:
                from openai import AsyncOpenAI

                self.client = (
                    AsyncOpenAI(api_key=self.api_key) if self.api_key else None
                )
            except ImportError:
                logger.warning(
                    "OpenAI package not installed. Install with: pip install openai"
                )
                self.client = None
        else:
            logger.warning(
                f"Unknown STT provider: {self.provider}. Using mock transcription."
            )
            self.client = None

    async def transcribe(self, audio_file) -> str:
        """Transcribe audio to text.

        Args:
            audio_file: Audio file (UploadFile or file-like object)

        Returns:
            Transcribed text
        """
        try:
            if self.provider == "openai" and self.client:
                # Read audio content
                audio_content = await audio_file.read()

                # Create a file-like object for the API
                audio_io = io.BytesIO(audio_content)
                audio_io.name = getattr(audio_file, "filename", "audio.wav")

                # Call Whisper API
                response = await self.client.audio.transcriptions.create(
                    model="whisper-1", file=audio_io
                )
                return response.text
            else:
                # Mock transcription
                return "[Mock transcription] Audio file received but STT not configured"

        except Exception as e:
            logger.error(f"Error transcribing audio: {str(e)}")
            return "[Error during transcription]"


_stt_service = None


async def get_stt_service() -> STTService:
    """Get or create STT service instance."""
    global _stt_service
    if _stt_service is None:
        _stt_service = STTService()
    return _stt_service
