"""Music: instrumental generation, Lyria 3 tracks and full songs.

- ``POST /music-generation/generate`` (JSON MusicGenerationRequest) ->
  ``{"track_id", "audio_url", "duration_seconds", "credits_used", ...}``
- ``GET /music-generation/music-history`` · ``.../music-history/{id}`` ·
  ``DELETE .../music-history/{id}``
- ``POST /music/lyria3/generate`` (form) -> ``{"track_id", "audio_url", ...}``
- Songs (vocals + lyrics): ``POST /music/songs`` -> the song with
  ``status: "generating_music"`` and ``music_job_id``;
  ``GET /music/songs/{id}/jobs/{job_id}`` -> ``{"status", "audio_url"}``
  (``processing`` | ``completed`` | ``failed``); ``GET|DELETE
  /music/songs/{id}`` · ``GET /music/songs``
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

from .._errors import VoiceMintError
from .._ops import Op, Req
from ._base import fields, form, seg
from ._polling import DEFAULT_MAX_INTERVAL, DEFAULT_TIMEOUT, poll


class _SongsOps:
    """Songs with vocals and lyrics (the Music app's Create page)."""

    def create(
        self,
        prompt: str,
        *,
        language: Optional[str] = None,
        genre: Optional[str] = None,
        mood: Optional[str] = None,
        tempo: Optional[str] = None,
        duration_seconds: Optional[int] = None,
        instrumental: Optional[bool] = None,
        custom_lyrics: Optional[str] = None,
        artist_slug: Optional[str] = None,
        persona_id: Optional[int] = None,
        vocal_gender: Optional[str] = None,
        weirdness: Optional[int] = None,
        style_influence: Optional[int] = None,
        exclude_styles: Optional[str] = None,
    ) -> Op:
        """Start a song. Returns it at once with ``status:
        "generating_music"``; :meth:`wait` returns it finished. Server
        defaults: Hindi, Bollywood, Romantic, Medium tempo, 180 s."""
        return (
            yield Req(
                "POST",
                "/music/songs",
                json=fields(
                    prompt=prompt,
                    language=language,
                    genre=genre,
                    mood=mood,
                    tempo=tempo,
                    duration_seconds=duration_seconds,
                    instrumental=instrumental,
                    custom_lyrics=custom_lyrics,
                    artist_slug=artist_slug,
                    persona_id=persona_id,
                    vocal_gender=vocal_gender,
                    weirdness=weirdness,
                    style_influence=style_influence,
                    exclude_styles=exclude_styles,
                ),
            )
        )

    def list(self, *, limit: Optional[int] = None, search: Optional[str] = None) -> Op:
        return (yield Req("GET", "/music/songs", params=fields(limit=limit, search=search)))

    def get(self, song_id: int) -> Op:
        return (yield Req("GET", f"/music/songs/{seg(song_id)}"))

    def delete(self, song_id: int) -> Op:
        return (yield Req("DELETE", f"/music/songs/{seg(song_id)}"))

    def job(self, song_id: int, job_id: str) -> Op:
        """``{"status": "processing" | "completed" | "failed", "audio_url"}``.
        Polling this is what moves a finished render onto the song."""
        return (yield Req("GET", f"/music/songs/{seg(song_id)}/jobs/{seg(job_id)}"))

    def wait(
        self,
        song_id: int,
        *,
        job_id: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        interval: float = 5.0,
        max_interval: float = DEFAULT_MAX_INTERVAL,
    ) -> Op:
        """Poll the song's render until it is ``completed`` and return the
        song; :class:`~voicemint.JobFailedError` if it failed. ``job_id``
        defaults to the song's ``music_job_id``."""
        if job_id is None:
            song = yield from _SongsOps.get(self, song_id)
            job_id = song.get("music_job_id")
            if song.get("status") in ("completed", "failed") and not job_id:
                return song
            if not job_id:
                raise VoiceMintError(f"Song {song_id} has no render job to wait for")
        yield from poll(
            lambda: _SongsOps.job(self, song_id, job_id),  # type: ignore[arg-type]
            label=f"Song {song_id}",
            timeout=timeout,
            interval=interval,
            max_interval=max_interval,
        )
        return (yield from _SongsOps.get(self, song_id))


class _MusicOps:
    """Instrumental music, Lyria 3 tracks, and songs (``music.songs``)."""

    _children = {"songs": _SongsOps}

    def generate(
        self,
        style: str,
        *,
        duration_seconds: Optional[int] = None,
        mood: Optional[str] = None,
        tempo_bpm: Optional[int] = None,
        key_signature: Optional[str] = None,
        time_signature: Optional[str] = None,
        instruments: Optional[Sequence[str]] = None,
        parameters: Optional[Mapping[str, Any]] = None,
        reference_track_id: Optional[str] = None,
        variation_amount: Optional[float] = None,
        loop: Optional[bool] = None,
    ) -> Op:
        """Generate an instrumental track. ``style`` e.g. ``electronic``,
        ``ambient``, ``pop``, ``rock``, ``jazz``, ``classical``, ``hip-hop``;
        ``mood`` e.g. ``happy``, ``relaxed``, ``energetic``. Returns
        ``{"track_id", "audio_url", ...}``; fetch the file with
        ``client.jobs.download(result["audio_url"])``."""
        return (
            yield Req(
                "POST",
                "/music-generation/generate",
                json=fields(
                    style=style,
                    duration_seconds=duration_seconds,
                    mood=mood,
                    tempo_bpm=tempo_bpm,
                    key_signature=key_signature,
                    time_signature=time_signature,
                    instruments=list(instruments) if instruments is not None else None,
                    parameters=dict(parameters) if parameters is not None else None,
                    reference_track_id=reference_track_id,
                    variation_amount=variation_amount,
                    loop=loop,
                ),
            )
        )

    def generate_lyria(
        self,
        prompt: str,
        *,
        variant: Optional[str] = None,
        output_format: Optional[str] = None,
        instrumental_only: Optional[bool] = None,
        lyrics: Optional[str] = None,
    ) -> Op:
        """Google Lyria 3: ``variant`` ``clip`` (short, default) or ``pro``;
        ``output_format`` ``mp3`` | ``wav``. Returns ``{"track_id",
        "audio_url", "lyrics", "credits_used", ...}``."""
        return (
            yield Req(
                "POST",
                "/music/lyria3/generate",
                data=form(
                    prompt=prompt,
                    variant=variant,
                    output_format=output_format,
                    instrumental_only=instrumental_only,
                    lyrics=lyrics,
                ),
            )
        )

    def history(self, *, limit: Optional[int] = None) -> Op:
        """Your generated tracks, newest first."""
        return (yield Req("GET", "/music-generation/music-history", params=fields(limit=limit)))

    def get_history_entry(self, entry_id: str) -> Op:
        return (yield Req("GET", f"/music-generation/music-history/{seg(entry_id)}"))

    def delete_history_entry(self, entry_id: str) -> Op:
        return (yield Req("DELETE", f"/music-generation/music-history/{seg(entry_id)}"))

