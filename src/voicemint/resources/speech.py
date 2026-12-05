"""Speech: the TTS and STT endpoints the VoiceMint web app uses.

- Text to speech: ``POST /text-to-speech/`` (backend/app/api/endpoints/speech/
  text_to_speech.py, ``text_to_speech``; body TextToSpeechRequest in
  backend/app/schemas/requests.py). The response body is the audio itself
  (``audio/<format>``), with ``X-Audio-URL``, ``X-Audio-Duration`` and
  ``X-History-Entry-ID`` headers. Note the trailing slash: the route is
  registered as ``/`` under the ``/text-to-speech`` prefix.
- Speech to text: ``POST /speech-to-text/transcribe`` (backend/app/api/
  endpoints/speech/speech_to_text.py, ``speech_to_text``): multipart
  ``file`` + form fields, returns TranscriptionResult JSON.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Dict, Mapping, Optional, Union

import httpx

from .._files import FileInput, to_file_part
from ..types import Transcription
from ._base import AsyncResource, SyncResource, fields

TTS_PATH = "/text-to-speech/"
STT_PATH = "/speech-to-text/transcribe"


@dataclass
class AudioResponse:
    """Audio returned by the API (text to speech, cloned voices, effects,
    translation, dubbing, audio processing)."""

    content: bytes
    content_type: str
    #: Stored copy of the audio, only when ``save_to_history=True``.
    audio_url: Optional[str] = None
    #: Generation time in seconds as reported by the server (``X-Audio-Duration``).
    duration: Optional[float] = None
    history_entry_id: Optional[str] = None
    #: Every response header (lower-case names), e.g. ``x-history-id`` or
    #: ``x-processed-url`` from voice effects.
    headers: Dict[str, str] = field(default_factory=dict)

    def write_to_file(self, path: Union[str, "os.PathLike[str]"]) -> None:
        with open(path, "wb") as fh:
            fh.write(self.content)

    @classmethod
    def from_response(cls, response: httpx.Response) -> "AudioResponse":
        return cls(
            content=response.content,
            content_type=response.headers.get("content-type", ""),
            audio_url=response.headers.get("x-audio-url") or None,
            duration=_float(response.headers.get("x-audio-duration")),
            history_entry_id=response.headers.get("x-history-entry-id") or None,
            headers={k.lower(): v for k, v in response.headers.items()},
        )


def _float(value: Optional[str]) -> Optional[float]:
    try:
        return float(value) if value else None
    except ValueError:
        return None


def _tts_body(
    text: str,
    voice: Optional[str],
    speed: Optional[float],
    format: str,
    provider: Optional[str],
    save_to_history: Optional[bool],
    history_type: Optional[str],
) -> Dict[str, Any]:
    return fields(
        text=text,
        voice=voice,
        speed=speed,
        format=format,
        provider=provider,
        save_to_history=save_to_history,
        history_type=history_type,
    )


def _bool(value: Optional[bool]) -> Optional[str]:
    return None if value is None else ("true" if value else "false")


def _stt_form(
    language: Optional[str],
    include_timestamps: Optional[bool],
    provider: Optional[str],
    save_to_history: Optional[bool],
) -> Mapping[str, Any]:
    return fields(
        language=language,
        include_timestamps=_bool(include_timestamps),
        provider=provider,
        save_to_history=_bool(save_to_history),
    )


class TextToSpeech(SyncResource):
    def create(
        self,
        text: str,
        *,
        voice: Optional[str] = None,
        speed: Optional[float] = None,
        format: str = "mp3",
        provider: Optional[str] = None,
        save_to_history: Optional[bool] = None,
        history_type: Optional[str] = None,
    ) -> AudioResponse:
        """Synthesize ``text``; returns the audio bytes.

        ``voice`` e.g. ``"alloy"`` (OpenAI) or a Gemini voice such as
        ``"Kore"`` with ``provider="gemini"``; ``speed`` 0.5-2.0; ``format``
        ``mp3`` | ``wav`` | ``ogg``; ``provider`` ``"openai"`` (default on
        the server) or ``"gemini"`` (premium). Costs credits (402 if short).
        """
        response = self._client.request(
            "POST",
            TTS_PATH,
            json=_tts_body(text, voice, speed, format, provider, save_to_history, history_type),
            headers={"Accept": "audio/*, application/json"},
            raw=True,
        )
        return AudioResponse.from_response(response)


class AsyncTextToSpeech(AsyncResource):
    async def create(
        self,
        text: str,
        *,
        voice: Optional[str] = None,
        speed: Optional[float] = None,
        format: str = "mp3",
        provider: Optional[str] = None,
        save_to_history: Optional[bool] = None,
        history_type: Optional[str] = None,
    ) -> AudioResponse:
        response = await self._client.request(
            "POST",
            TTS_PATH,
            json=_tts_body(text, voice, speed, format, provider, save_to_history, history_type),
            headers={"Accept": "audio/*, application/json"},
            raw=True,
        )
        return AudioResponse.from_response(response)


class SpeechToText(SyncResource):
    def transcribe(
        self,
        file: FileInput,
        *,
        language: Optional[str] = None,
        include_timestamps: Optional[bool] = None,
        provider: Optional[str] = None,
        save_to_history: Optional[bool] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Transcription:
        """Transcribe an audio file (mp3, wav, ogg, m4a, flac, webm).

        ``language`` is a 2-letter code (server default ``"en"``);
        ``provider`` ``"openai"`` (fast) or ``"gemini"`` (emotion-focused,
        pricier). The server saves to history unless ``save_to_history=False``.
        """
        return self._client.request(
            "POST",
            STT_PATH,
            files={"file": to_file_part(file, filename, content_type, default_name="audio.mp3")},
            data=_stt_form(language, include_timestamps, provider, save_to_history),
        )


class AsyncSpeechToText(AsyncResource):
    async def transcribe(
        self,
        file: FileInput,
        *,
        language: Optional[str] = None,
        include_timestamps: Optional[bool] = None,
        provider: Optional[str] = None,
        save_to_history: Optional[bool] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Transcription:
        return await self._client.request(
            "POST",
            STT_PATH,
            files={"file": to_file_part(file, filename, content_type, default_name="audio.mp3")},
            data=_stt_form(language, include_timestamps, provider, save_to_history),
        )
