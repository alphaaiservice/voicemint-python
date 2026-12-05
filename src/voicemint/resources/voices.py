"""Voice Lab: cloned voices and the voice catalogue.

- ``GET /voice-cloning/voices`` · ``GET|DELETE /voice-cloning/voice/{id}``
- ``POST /voice-cloning/clone`` (multipart: ``file``, ``voice_name``,
  ``description``, ``metadata``) -> ``{"voice_id", "status",
  "characteristics", "preview_url", ...}``
- ``POST /voice-cloning/generate`` (JSON) -> the audio itself
- ``GET /voice-profiles/catalog`` -> premade voices by category
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from .._files import FileInput, to_file_part
from .._ops import Op, Req
from ..types import ClonedVoice, VoiceCatalog
from ._base import fields, form, json_text, seg
from .speech import AudioResponse


class _VoicesOps:
    """Cloned voices (Voice Lab → Voice cloning)."""

    def list(self, *, status: Optional[str] = None, public_only: Optional[bool] = None) -> Op:
        """Your cloned voices. ``status``: ``pending`` | ``processing`` |
        ``training`` | ``completed`` | ``failed`` | ``cancelled``."""
        result: "list[ClonedVoice]" = yield Req(
            "GET", "/voice-cloning/voices", params=fields(status=status, public_only=public_only)
        )
        return result

    def get(self, voice_id: str) -> Op:
        """One cloned voice (status, training progress, characteristics)."""
        result: ClonedVoice = yield Req("GET", f"/voice-cloning/voice/{seg(voice_id)}")
        return result

    def clone(
        self,
        file: FileInput,
        name: str,
        *,
        description: Optional[str] = None,
        metadata: Optional[Union[Mapping[str, Any], str]] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Clone a voice from one clean recording (wav/mp3/m4a, 10 s or more
        of a single speaker). Returns ``{"voice_id", "status", ...}``; use the
        ``voice_id`` with :meth:`speak`. Costs credits."""
        result: Dict[str, Any] = yield Req(
            "POST",
            "/voice-cloning/clone",
            files={"file": to_file_part(file, filename, content_type, default_name="sample.wav")},
            data=form(voice_name=name, description=description, metadata=json_text(metadata)),
        )
        return result

    def delete(self, voice_id: str) -> Op:
        result: Dict[str, Any] = yield Req("DELETE", f"/voice-cloning/voice/{seg(voice_id)}")
        return result

    def speak(
        self,
        voice_id: str,
        text: str,
        *,
        output_format: Optional[str] = None,
        speed: Optional[float] = None,
        pitch: Optional[int] = None,
        emotion: Optional[str] = None,
        style: Optional[str] = None,
    ) -> Op:
        """Say ``text`` in a cloned voice; returns the audio
        (:class:`AudioResponse`). ``output_format`` default ``mp3``."""
        response = yield Req(
            "POST",
            "/voice-cloning/generate",
            json=fields(
                text=text,
                voice_clone_id=voice_id,
                output_format=output_format,
                speed=speed,
                pitch=pitch,
                emotion=emotion,
                style=style,
            ),
            headers={"Accept": "audio/*, application/json"},
            raw=True,
        )
        return AudioResponse.from_response(response)

    def catalog(
        self, *, category: Optional[str] = None, skip: Optional[int] = None, limit: Optional[int] = None
    ) -> Op:
        """Premade voices you can use for text to speech and agents, by
        category, with the providers available."""
        result: VoiceCatalog = yield Req(
            "GET", "/voice-profiles/catalog", params=fields(category=category, skip=skip, limit=limit)
        )
        return result
