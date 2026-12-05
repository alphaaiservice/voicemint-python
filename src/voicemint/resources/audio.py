"""Voice Lab: voice isolation, voice effects (voice changer) and audio tools.

- ``POST /audio-processing/isolate`` (multipart ``file``, ``preset``,
  ``options`` JSON, ``title``) -> ``{"jobId", "status", "progress", "tracks"}``
- ``GET|DELETE /audio-processing/jobs/{id}`` ·
  ``GET /audio-processing/jobs/{id}/tracks/{track_id}`` (the audio) ·
  ``GET /audio-processing/isolation-presets``
- ``GET /voice-effects/effects`` · ``POST /voice-effects/apply`` (multipart
  ``file``, ``effects`` JSON list, ``save_to_history``) -> the audio
- ``POST /audio-processing/process`` · ``/convert`` (-> audio) · ``/info``
  (-> JSON) · ``GET /audio-processing/formats``
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Union

from .._files import FileInput, to_file_part
from .._ops import Op, Req
from ._base import form, json_text, seg
from ._polling import DEFAULT_INTERVAL, DEFAULT_MAX_INTERVAL, DEFAULT_TIMEOUT, poll
from .speech import AudioResponse

AUDIO_ACCEPT = {"Accept": "audio/*, application/json"}

#: Presets accepted by :meth:`isolate`.
ISOLATION_PRESETS = ("vocals", "instrumental", "karaoke", "stems", "drums_bass")


def _effects(effects: Union[str, Sequence[Any]]) -> Any:
    """Accept ``["robot", ...]`` or ``[{"type": "pitch_shift", "parameters":
    {...}}, ...]`` (what the API takes)."""
    if isinstance(effects, str):
        return effects
    out: List[Any] = []
    for effect in effects:
        out.append({"type": effect, "parameters": {}} if isinstance(effect, str) else dict(effect))
    return json_text(out)


class _AudioOps:
    """Voice isolation, voice effects and audio processing."""

    def isolate(
        self,
        file: FileInput,
        preset: str = "vocals",
        *,
        options: Optional[Mapping[str, Any]] = None,
        title: Optional[str] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Separate a recording (``vocals`` | ``instrumental`` | ``karaoke`` |
        ``stems`` | ``drums_bass``). Returns the job ``{"jobId", "status",
        ...}``; :meth:`wait_job` returns the finished job, whose
        ``result.tracks`` you fetch with :meth:`download_track`."""
        return (
            yield Req(
                "POST",
                "/audio-processing/isolate",
                files={"file": to_file_part(file, filename, content_type, default_name="audio.wav")},
                data=form(preset=preset, options=json_text(dict(options or {})), title=title),
            )
        )

    def get_job(self, job_id: str) -> Op:
        return (yield Req("GET", f"/audio-processing/jobs/{seg(job_id)}"))

    def cancel_job(self, job_id: str) -> Op:
        return (yield Req("DELETE", f"/audio-processing/jobs/{seg(job_id)}"))

    def wait_job(
        self,
        job_id: str,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        interval: float = DEFAULT_INTERVAL,
        max_interval: float = DEFAULT_MAX_INTERVAL,
    ) -> Op:
        """Poll :meth:`get_job` until ``completed`` or ``failed``
        (:class:`~voicemint.JobFailedError`)."""
        job: Dict[str, Any] = yield from poll(
            lambda: _AudioOps.get_job(self, job_id),
            label=f"Isolation job {job_id}",
            timeout=timeout,
            interval=interval,
            max_interval=max_interval,
        )
        return job

    def download_track(self, job_id: str, track_id: str) -> Op:
        """One separated track's audio (:class:`AudioResponse`)."""
        response = yield Req(
            "GET",
            f"/audio-processing/jobs/{seg(job_id)}/tracks/{seg(track_id)}",
            headers={"Accept": "*/*"},
            raw=True,
        )
        return AudioResponse.from_response(response)

    def isolation_presets(self) -> Op:
        return (yield Req("GET", "/audio-processing/isolation-presets"))

    def effects(self) -> Op:
        """The voice effects :meth:`apply_effects` accepts, with parameters."""
        return (yield Req("GET", "/voice-effects/effects"))

    def apply_effects(
        self,
        file: FileInput,
        effects: Union[str, Sequence[Any]],
        *,
        save_to_history: Optional[bool] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Voice changer: apply effects in order, e.g. ``["robot"]`` or
        ``[{"type": "pitch_shift", "parameters": {"semitones": 4}}]``.
        Returns the processed audio; with history on, ``headers`` carry
        ``x-history-id`` and ``x-processed-url``."""
        response = yield Req(
            "POST",
            "/voice-effects/apply",
            files={"file": to_file_part(file, filename, content_type, default_name="audio.wav")},
            data=form(effects=_effects(effects), save_to_history=save_to_history),
            headers=AUDIO_ACCEPT,
            raw=True,
        )
        return AudioResponse.from_response(response)

    def process(
        self,
        file: FileInput,
        options: Mapping[str, Any],
        *,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Enhance / normalise / trim a recording; ``options`` is sent as the
        ``processing_options`` JSON (``format`` picks the output format).
        The file name's extension must be a supported format."""
        response = yield Req(
            "POST",
            "/audio-processing/process",
            files={"file": to_file_part(file, filename, content_type, default_name="audio.wav")},
            data=form(processing_options=json_text(dict(options))),
            headers=AUDIO_ACCEPT,
            raw=True,
        )
        return AudioResponse.from_response(response)

    def convert(
        self,
        file: FileInput,
        output_format: str,
        *,
        options: Optional[Mapping[str, Any]] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Convert to ``mp3`` | ``wav`` | ``flac`` | ``aac`` | ``ogg``
        (``options``: ``sample_rate``, ``channels``, ...)."""
        response = yield Req(
            "POST",
            "/audio-processing/convert",
            files={"file": to_file_part(file, filename, content_type, default_name="audio.wav")},
            data=form(output_format=output_format, options=json_text(dict(options)) if options else None),
            headers=AUDIO_ACCEPT,
            raw=True,
        )
        return AudioResponse.from_response(response)

    def info(
        self, file: FileInput, *, filename: Optional[str] = None, content_type: Optional[str] = None
    ) -> Op:
        """Duration, sample rate, channels, bitrate ... of a recording."""
        return (
            yield Req(
                "POST",
                "/audio-processing/info",
                files={"file": to_file_part(file, filename, content_type, default_name="audio.wav")},
            )
        )

    def formats(self) -> Op:
        return (yield Req("GET", "/audio-processing/formats"))
