from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict
from urllib.parse import quote

if TYPE_CHECKING:  # pragma: no cover
    from .._client import AsyncVoiceMint, VoiceMint


def seg(value: Any) -> str:
    """One URL path segment, escaped (ids never contain '/', but be safe)."""
    value = str(value)
    if not value:
        raise ValueError("An id argument must not be empty")
    return quote(value, safe="")


def fields(**kwargs: Any) -> Dict[str, Any]:
    """Keyword arguments that were actually given (not None)."""
    return {k: v for k, v in kwargs.items() if v is not None}


class SyncResource:
    def __init__(self, client: "VoiceMint") -> None:
        self._client = client


class AsyncResource:
    def __init__(self, client: "AsyncVoiceMint") -> None:
        self._client = client
