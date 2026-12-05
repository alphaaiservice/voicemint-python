"""Voice Lab: translation and dubbing.

- ``POST /translation/translate-text`` (JSON) -> TranslateTextResponse
- ``POST /translation/translate-audio`` (multipart ``file``; options in the
  query string) -> the translated audio
- ``POST /translation/detect-language`` ``{"text"}`` · ``GET /translation/languages``
- ``POST /translation/translate-audio-job`` (multipart) -> a job;
  ``GET /translation/job/{id}/status`` · ``/result`` · ``GET /translation/jobs``
  · ``DELETE /translation/job/{id}``
- ``POST /dubbing/dub`` (multipart ``file``; options in the query string)
  -> the dubbed audio (wav)
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

from .._files import FileInput, to_file_part
from .._ops import Op, Req
from ._base import fields, form, seg
from ._polling import DEFAULT_INTERVAL, DEFAULT_MAX_INTERVAL, DEFAULT_TIMEOUT, poll
from .speech import AudioResponse

AUDIO_ACCEPT = {"Accept": "audio/*, application/json"}


class _TranslationOps:
    """Text, audio and speech translation, and audio dubbing."""

    def text(
        self,
        text: str,
        target_language: str,
        *,
        source_language: Optional[str] = None,
        format: Optional[str] = None,
        preserve_formatting: Optional[bool] = None,
        context: Optional[str] = None,
        glossary: Optional[Mapping[str, str]] = None,
        provider: Optional[str] = None,
    ) -> Op:
        """Translate text. ``source_language`` defaults to ``"auto"``;
        ``format`` ``text`` | ``audio`` | ``both`` (``audio_url`` is set for
        the last two); ``provider`` ``openai`` | ``google`` | ``azure`` |
        ``auto``."""
        return (
            yield Req(
                "POST",
                "/translation/translate-text",
                json=fields(
                    text=text,
                    target_language=target_language,
                    source_language=source_language,
                    format=format,
                    preserve_formatting=preserve_formatting,
                    context=context,
                    glossary=dict(glossary) if glossary else None,
                    provider=provider,
                ),
            )
        )

    def audio(
        self,
        file: FileInput,
        target_language: str,
        *,
        source_language: Optional[str] = None,
        preserve_voice: Optional[bool] = None,
        voice_id: Optional[str] = None,
        enhance_audio: Optional[bool] = None,
        provider: Optional[str] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Speech in, translated speech out (:class:`AudioResponse`). The
        upload must be an audio file of at least 1 KB."""
        response = yield Req(
            "POST",
            "/translation/translate-audio",
            params=fields(
                target_language=target_language,
                source_language=source_language,
                preserve_voice=preserve_voice,
                voice_id=voice_id,
                enhance_audio=enhance_audio,
                provider=provider,
            ),
            files={"file": to_file_part(file, filename, content_type, default_name="audio.mp3")},
            headers=AUDIO_ACCEPT,
            raw=True,
        )
        return AudioResponse.from_response(response)

    def detect_language(self, text: str) -> Op:
        return (yield Req("POST", "/translation/detect-language", json={"text": text}))

    def languages(self) -> Op:
        """Supported languages (text, audio and auto-detection)."""
        return (yield Req("GET", "/translation/languages"))

    def create_audio_job(
        self,
        file: FileInput,
        target_language: str,
        *,
        source_language: Optional[str] = None,
        preserve_voice: Optional[bool] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Start translating a longer recording in the background; returns
        the job (``job_id``, ``status``, ``progress``). Follow it with
        :meth:`wait_job` and read it with :meth:`job_result`."""
        return (
            yield Req(
                "POST",
                "/translation/translate-audio-job",
                files={"file": to_file_part(file, filename, content_type, default_name="audio.mp3")},
                data=form(
                    target_language=target_language,
                    source_language=source_language,
                    preserve_voice=preserve_voice,
                ),
            )
        )

    def get_job(self, job_id: str) -> Op:
        return (yield Req("GET", f"/translation/job/{seg(job_id)}/status"))

    def job_result(self, job_id: str) -> Op:
        """Source and translated text, and ``translated_audio_url``."""
        return (yield Req("GET", f"/translation/job/{seg(job_id)}/result"))

    def list_jobs(self, *, limit: Optional[int] = None, status: Optional[str] = None) -> Op:
        return (yield Req("GET", "/translation/jobs", params=fields(limit=limit, status=status)))

    def delete_job(self, job_id: str) -> Op:
        return (yield Req("DELETE", f"/translation/job/{seg(job_id)}"))

    def wait_job(
        self,
        job_id: str,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        interval: float = DEFAULT_INTERVAL,
        max_interval: float = DEFAULT_MAX_INTERVAL,
    ) -> Op:
        """Poll :meth:`get_job` until ``completed`` (returned) or ``failed``
        (:class:`~voicemint.JobFailedError`)."""
        job: Dict[str, Any] = yield from poll(
            lambda: _TranslationOps.get_job(self, job_id),
            label=f"Translation job {job_id}",
            timeout=timeout,
            interval=interval,
            max_interval=max_interval,
        )
        return job

    def dub(
        self,
        file: FileInput,
        target_language: str,
        source_language: str,
        *,
        voice: Optional[str] = None,
        preserve_timing: Optional[bool] = None,
        provider: Optional[str] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Dub an audio file into ``target_language``; returns the dubbed
        audio (wav). Costs credits."""
        response = yield Req(
            "POST",
            "/dubbing/dub",
            params=fields(
                source_language=source_language,
                target_language=target_language,
                voice=voice,
                preserve_timing=preserve_timing,
                provider=provider,
            ),
            files={"file": to_file_part(file, filename, content_type, default_name="audio.mp3")},
            headers=AUDIO_ACCEPT,
            raw=True,
        )
        return AudioResponse.from_response(response)
