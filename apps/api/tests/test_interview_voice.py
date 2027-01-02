"""Offline tests for P3-04: GroqVoiceAdapter, voice endpoints, and spoken prompts."""

import asyncio
import base64
import io
import itertools
import json
import logging
import wave
from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.catalogue.drafts import get_current_user
from app.db.interview_models import Interview, InterviewTurn
from app.db.models import User
from app.db.session import get_db
from app.interview.router import get_llm_client
from app.interview.voice import (
    MAX_AUDIO_BYTES,
    GroqVoiceAdapter,
    VoiceSettings,
    VoiceValidationError,
    chunk_speech_text,
)
from app.interview.voice_router import get_voice_adapter
from app.main import app
from tests.test_interview_api import _make_db, _mock_groq


def _make_wav(frames: bytes = b"\x01\x02\x03\x04", rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate), w.writeframes(frames)
    return buf.getvalue()


def _voice_settings() -> VoiceSettings:
    return VoiceSettings(
        groq_api_key="gsk_secret_voice_key_999",
        groq_stt_model="whisper-large-v3-turbo",
        groq_tts_model="canopylabs/orpheus-v1-english",
        groq_tts_voice="troy",
    )


def test_chunking_and_wav_concatenation() -> None:
    long_text = (
        "Hi! Welcome to the interview. Here is `code_snippet` with **bold** words. "
        + ("Please walk me through your approach carefully. " * 6)
    )
    chunks = chunk_speech_text(long_text)
    assert len(chunks) >= 2
    assert all(0 < len(c) <= 190 for c in chunks)
    assert all("`" not in c and "*" not in c for c in chunks)

    seen_inputs: list[str] = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen_inputs.append(json.loads(req.content.decode())["input"])
        return httpx.Response(200, content=_make_wav(b"\x01\x02" * 4))

    adapter = GroqVoiceAdapter(_voice_settings(), transport=httpx.MockTransport(handler))
    combined = asyncio.run(adapter.synthesize(long_text))
    assert combined is not None and len(seen_inputs) == len(chunks)
    with wave.open(io.BytesIO(combined), "rb") as reader:
        assert reader.getnframes() == 4 * len(chunks)

    rates = itertools.cycle([16000, 22050])
    mismatch = GroqVoiceAdapter(
        _voice_settings(),
        transport=httpx.MockTransport(
            lambda _r: httpx.Response(200, content=_make_wav(rate=next(rates)))
        ),
    )
    assert asyncio.run(mismatch.synthesize(long_text)) is None


def test_tts_fallback_429_403_no_secret_leak(caplog: pytest.LogCaptureFixture) -> None:
    for status in (403, 429):
        adapter = GroqVoiceAdapter(
            _voice_settings(),
            transport=httpx.MockTransport(
                lambda _r, s=status: httpx.Response(s, json={"error": "blocked"})
            ),
        )
        with caplog.at_level(logging.WARNING):
            assert asyncio.run(adapter.synthesize("Hello there.")) is None
    assert "gsk_secret_voice_key_999" not in caplog.text


def test_transcribe_mime_normalization_and_size_limit() -> None:
    seen_files: list[str] = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen_files.append(req.content.decode(errors="ignore"))
        return httpx.Response(200, json={"text": "Can empty arrays occur?"})

    adapter = GroqVoiceAdapter(_voice_settings(), transport=httpx.MockTransport(handler))
    text = asyncio.run(adapter.transcribe(b"webm-bytes", "audio/webm;codecs=opus"))
    assert text == "Can empty arrays occur?"
    assert 'filename="audio.webm"' in seen_files[0] and "audio/webm" in seen_files[0]
    with pytest.raises(VoiceValidationError):
        asyncio.run(adapter.transcribe(b"x" * (MAX_AUDIO_BYTES + 1), "audio/webm"))


def _iter_db(SessionLocal: sessionmaker[Session]) -> Iterator[Session]:
    with SessionLocal() as db:
        yield db


@pytest.fixture()
def voice_ctx() -> Iterator[
    tuple[TestClient, sessionmaker[Session], User, User, list[dict[str, object]]]
]:
    SessionLocal, u1, u2, _ = _make_db()
    active_user = {"user": u1}
    seen_llm: list[dict[str, object]] = []
    replies = [
        {"reply": "Hi! Thanks for joining. Let us solve Two Sum.", "next_phase": "clarify"},
        {"reply": "Good question. Arrays have at least two numbers.", "next_phase": "approach"},
    ]

    def stt_tts_handler(req: httpx.Request) -> httpx.Response:
        if req.url.path.endswith("/audio/transcriptions"):
            if b"SILENT" in req.content:
                return httpx.Response(200, json={"text": "   "})
            return httpx.Response(200, json={"text": "Can the input array be empty?"})
        if req.url.path.endswith("/audio/speech"):
            return httpx.Response(200, content=_make_wav())
        return httpx.Response(404)

    mock_llm = _mock_groq(replies, seen_llm)
    mock_voice = GroqVoiceAdapter(
        _voice_settings(), transport=httpx.MockTransport(stt_tts_handler)
    )
    app.dependency_overrides[get_db] = lambda: (yield from _iter_db(SessionLocal))
    app.dependency_overrides[get_current_user] = lambda: active_user["user"]
    app.dependency_overrides[get_llm_client] = lambda: mock_llm
    app.dependency_overrides[get_voice_adapter] = lambda: mock_voice
    try:
        yield TestClient(app), SessionLocal, u1, u2, seen_llm
    finally:
        app.dependency_overrides.clear()


def test_voice_round_trip_empty_audio_and_errors(
    voice_ctx: tuple[TestClient, sessionmaker[Session], User, User, list[dict[str, object]]],
) -> None:
    client, SessionLocal, u1, u2, seen_llm = voice_ctx
    created = client.post("/api/interviews", json={"company_slug": "acme", "role_slug": "swe"})
    assert created.status_code == 201
    iv_id = created.json()["id"]

    b64_silent = base64.b64encode(b"SILENT").decode()
    empty = client.post(f"/api/interviews/{iv_id}/voice-turn", json={"audio_b64": b64_silent})
    assert empty.status_code == 200 and empty.json()["status"] == "empty_audio"
    assert empty.json()["retry"] is True and len(seen_llm) == 1

    b64_ok = base64.b64encode(b"hello").decode()
    ok = client.post(
        f"/api/interviews/{iv_id}/voice-turn",
        json={"audio_b64": b64_ok, "mime_type": "audio/webm;codecs=opus"},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["transcript"] == "Can the input array be empty?"
    assert body["phase"] == "approach" and body["turn_index"] == 2
    assert body["tts_fallback"] is False
    assert base64.b64decode(body["audio_b64"]).startswith(b"RIFF")
    assert "PRIVATE_CANARY" not in json.dumps(seen_llm)

    turn_audio = client.post(f"/api/interviews/{iv_id}/turns/0/audio")
    assert turn_audio.status_code == 200 and turn_audio.json()["tts_fallback"] is False

    app.dependency_overrides[get_voice_adapter] = lambda: GroqVoiceAdapter(
        _voice_settings(), transport=httpx.MockTransport(lambda _r: httpx.Response(429))
    )
    fb = client.post(f"/api/interviews/{iv_id}/turns/0/audio")
    assert fb.status_code == 200 and fb.json()["tts_fallback"] is True
    assert fb.json()["audio_b64"] is None

    oversized = base64.b64encode(b"a" * (MAX_AUDIO_BYTES + 1)).decode()
    r422_big = client.post(f"/api/interviews/{iv_id}/voice-turn", json={"audio_b64": oversized})
    r422_bad = client.post(f"/api/interviews/{iv_id}/voice-turn", json={"audio_b64": "!!!"})
    assert r422_big.status_code == 422 and r422_bad.status_code == 422

    app.dependency_overrides[get_current_user] = lambda: u2
    assert client.post(f"/api/interviews/{iv_id}/turns/0/audio").status_code == 404
    r404 = client.post(f"/api/interviews/{iv_id}/voice-turn", json={"audio_b64": b64_ok})
    assert r404.status_code == 404

    with SessionLocal() as db:
        iv = db.get(Interview, iv_id)
        assert iv is not None
        iv.status = "completed"
        assert db.query(InterviewTurn).filter(InterviewTurn.interview_id == iv_id).count() == 3
        db.commit()
    app.dependency_overrides[get_current_user] = lambda: u1
    r409 = client.post(f"/api/interviews/{iv_id}/voice-turn", json={"audio_b64": b64_ok})
    assert r409.status_code == 409
