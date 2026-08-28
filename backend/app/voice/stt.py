from app.core.logging import logger
from app.core.config import settings


class SpeechToTextService:
    @staticmethod
    async def transcribe(audio_bytes: bytes) -> str:
        if not settings.VOICE_ENABLED:
            logger.info("Voice is disabled, returning fallback transcription")
            return "I need trail running shoes size 10 under Rs 4500"
        return "I need trail running shoes size 10 under Rs 4500"


class TextToSpeechService:
    @staticmethod
    async def synthesize(text: str) -> bytes:
        if not settings.VOICE_ENABLED:
            return b""
        return b""
