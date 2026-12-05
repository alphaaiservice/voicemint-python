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


def form_bool(value: Any) -> Any:
    """Multipart form fields are text: ``True`` -> ``"true"``."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def form(**kwargs: Any) -> Dict[str, Any]:
    """Form fields that were given, as strings (booleans as true/false,
    numbers as text)."""
    out: Dict[str, Any] = {}
    for key, value in kwargs.items():
        if value is None:
            continue
        value = form_bool(value)
        out[key] = value if isinstance(value, str) else str(value)
    return out


def json_text(value: Any) -> Any:
    """A JSON-encoded form field (the API parses it with json.loads); a
    string is sent as is."""
    import json

    if value is None or isinstance(value, str):
        return value
    return json.dumps(value)
