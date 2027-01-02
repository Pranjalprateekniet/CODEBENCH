"""Swappable Phase 3 voice-to-voice adapter (Groq Whisper STT + Orpheus TTS)."""

import io
import logging
import re
import wave
from typing import Protocol

import httpx
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.interview.llm_client import LLMRateLimitError, LLMUnavailableError

logger = logging.getLogger(__name__)

MAX_AUDIO_BYTES = 5 * 1024 * 1024
MAX_TTS_CHUNK_CHARS = 190

_MIME_EXT_MAP: dict[str, str] = {
    "audio/webm": ".webm",
    "audio/mp4": ".mp4",
    "audio/m4a": ".mp4",
    "audio/x-m4a": ".mp4",
    "audio/ogg": ".ogg",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/wave": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
}
_CODE_BLOCK_RE = re.compile(r"```[\s\S]*?```")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


class VoiceValidationError(ValueError):
    """Raised when an audio payload violates size or format constraints."""


class VoiceSettings(BaseSettings):
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_api_key: str = ""
    groq_stt_model: str = "whisper-large-v3-turbo"
    groq_tts_model: str = "canopylabs/orpheus-v1-english"
    groq_tts_voice: str = "troy"
    groq_voice_timeout_sec: float = 30.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class VoiceAdapter(Protocol):
    """Swappable STT/TTS interface (Groq now; LiveKit/Pipecat later)."""

    async def transcribe(self, audio_bytes: bytes, mime_type: str) -> str: ...

    async def synthesize(self, text: str) -> bytes | None: ...


def normalize_mime_and_ext(mime_type: str) -> tuple[str, str]:
    """Strip codec params from MIME type and map to a Groq-accepted extension."""
    base = mime_type.split(";", 1)[0].strip().lower() or "audio/webm"
    return base, _MIME_EXT_MAP.get(base, ".webm")


def clean_for_speech(text: str) -> str:
    """Strip markdown formatting, code blocks, and backticks for spoken TTS."""
    cleaned = _CODE_BLOCK_RE.sub(" ", text)
    cleaned = re.sub(r"[`*_#>]+", "", cleaned)
    cleaned = re.sub(r"^\s*[-+•]\s+", "", cleaned, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", cleaned).strip()


def chunk_speech_text(text: str, limit: int = MAX_TTS_CHUNK_CHARS) -> list[str]:
    """Split cleaned text on sentence/word boundaries into chunks <= limit chars."""
    cleaned = clean_for_speech(text)
    if not cleaned:
        return []
    chunks: list[str] = []
    current = ""
    for sentence in _SENTENCE_SPLIT_RE.split(cleaned):
        if not sentence:
            continue
        if len(sentence) <= limit:
            candidate = f"{current} {sentence}".strip() if current else sentence
            if len(candidate) <= limit:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = sentence
            continue
        if current:
            chunks.append(current)
            current = ""
        for word in sentence.split():
            if len(word) > limit:
                if current:
                    chunks.append(current)
                    current = ""
                chunks.extend(word[i : i + limit] for i in range(0, len(word), limit))
            else:
                candidate = f"{current} {word}".strip() if current else word
                if len(candidate) <= limit:
                    current = candidate
                else:
                    chunks.append(current)
                    current = word
    if current:
        chunks.append(current)
    return chunks


def concat_wav_chunks(wav_chunks: list[bytes]) -> bytes | None:
    """Concatenate PCM WAV chunks after verifying matching audio parameters."""
    if not wav_chunks:
        return None
    params: tuple[int, int, int] | None = None
    frames: list[bytes] = []
    try:
        for raw in wav_chunks:
            with wave.open(io.BytesIO(raw), "rb") as reader:
                chunk_params = (reader.getnchannels(), reader.getsampwidth(), reader.getframerate())
                if params is None:
                    params = chunk_params
                elif chunk_params != params:
                    logger.warning("WAV chunk parameter mismatch; falling back to browser TTS")
                    return None
                frames.append(reader.readframes(reader.getnframes()))
    except (wave.Error, EOFError):
        logger.warning("Invalid WAV payload from TTS; falling back to browser TTS")
        return None
    assert params is not None
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(params[0])
        writer.setsampwidth(params[1])
        writer.setframerate(params[2])
        writer.writeframes(b"".join(frames))
    return out.getvalue()


class GroqVoiceAdapter:
    """Groq Whisper STT + Orpheus TTS implementation of VoiceAdapter."""

    def __init__(
        self,
        settings: VoiceSettings | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.settings = settings or VoiceSettings()
        self._transport = transport

    def _auth_headers(self) -> dict[str, str]:
        if not self.settings.groq_api_key:
            return {}
        return {"Authorization": f"Bearer {self.settings.groq_api_key}"}

    async def transcribe(self, audio_bytes: bytes, mime_type: str) -> str:
        """Transcribe audio bytes via Groq Whisper STT."""
        if not audio_bytes:
            raise VoiceValidationError("Audio payload is empty")
        if len(audio_bytes) > MAX_AUDIO_BYTES:
            raise VoiceValidationError("Audio payload exceeds 5 MB limit")
        clean_mime, ext = normalize_mime_and_ext(mime_type)
        url = f"{self.settings.groq_base_url.rstrip('/')}/audio/transcriptions"
        try:
            async with httpx.AsyncClient(
                headers=self._auth_headers(),
                timeout=self.settings.groq_voice_timeout_sec,
                transport=self._transport,
            ) as client:
                resp = await client.post(
                    url,
                    files={"file": (f"audio{ext}", audio_bytes, clean_mime)},
                    data={
                        "model": self.settings.groq_stt_model,
                        "language": "en",
                        "response_format": "json",
                    },
                )
        except httpx.RequestError as exc:
            raise LLMUnavailableError(f"STT request failed: {type(exc).__name__}") from exc
        if resp.status_code == 429:
            raise LLMRateLimitError("STT rate limit exceeded")
        if resp.status_code >= 400:
            raise LLMUnavailableError(f"STT provider returned HTTP {resp.status_code}")
        return str(resp.json().get("text") or "").strip()

    async def synthesize(self, text: str) -> bytes | None:
        """Synthesize spoken WAV audio via Groq Orpheus TTS, returning None on failure."""
        chunks = chunk_speech_text(text)
        if not chunks:
            return None
        url = f"{self.settings.groq_base_url.rstrip('/')}/audio/speech"
        wav_parts: list[bytes] = []
        try:
            async with httpx.AsyncClient(
                headers={**self._auth_headers(), "Content-Type": "application/json"},
                timeout=self.settings.groq_voice_timeout_sec,
                transport=self._transport,
            ) as client:
                for chunk in chunks:
                    resp = await client.post(
                        url,
                        json={
                            "model": self.settings.groq_tts_model,
                            "voice": self.settings.groq_tts_voice,
                            "input": chunk,
                            "response_format": "wav",
                        },
                    )
                    if resp.status_code >= 400:
                        logger.warning(
                            "Groq TTS degraded (status=%s); falling back to browser TTS",
                            resp.status_code,
                        )
                        return None
                    wav_parts.append(resp.content)
        except httpx.RequestError as exc:
            logger.warning(
                "Groq TTS request failed (%s); falling back to browser TTS",
                type(exc).__name__,
            )
            return None
        return concat_wav_chunks(wav_parts)

