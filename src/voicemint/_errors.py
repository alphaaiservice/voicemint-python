"""Exceptions raised by the VoiceMint SDK."""

from __future__ import annotations

import json
from typing import Any, Mapping, Optional

__all__ = [
    "VoiceMintError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "PermissionDeniedError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "InternalServerError",
    "APIConnectionError",
    "APITimeoutError",
]


class VoiceMintError(Exception):
    """Base class for every error this SDK raises."""


class APIError(VoiceMintError):
    """The API answered with an error status.

    ``status`` is the HTTP status, ``message`` the readable text taken from
    the response's ``detail`` field, ``body`` the parsed JSON body (or the raw
    text when the body is not JSON) and ``headers`` the response headers.
    """

    def __init__(
        self,
        message: str,
        *,
        status: int,
        body: Any = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.status_code = status
        self.body = body
        self.headers = dict(headers or {})

    def __str__(self) -> str:
        return f"{self.status}: {self.message}"


class BadRequestError(APIError):
    """400 — the request was understood but rejected (e.g. a bad reference)."""


class AuthenticationError(APIError):
    """401 — missing, wrong, revoked or expired API key."""


class InsufficientCreditsError(APIError):
    """402 — the key owner's account does not have enough credits."""


class PermissionDeniedError(APIError):
    """403 — endpoint not available to API keys, outside the key's
    permissions, or the owner's account is inactive."""


class NotFoundError(APIError):
    """404 — the resource does not exist or is not yours."""


class ValidationError(APIError):
    """422 — the request body or parameters failed validation."""


class RateLimitError(APIError):
    """429 — over the key's per-minute limit. ``retry_after`` is the number of
    seconds the server asked us to wait (``None`` if it did not say)."""

    def __init__(self, message: str, *, retry_after: Optional[float] = None, **kwargs: Any) -> None:
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class InternalServerError(APIError):
    """5xx — the server failed. Idempotent requests are retried automatically."""


class APIConnectionError(VoiceMintError):
    """The request never got an HTTP answer (DNS, refused connection, reset...)."""


class APITimeoutError(APIConnectionError):
    """The request timed out."""


_BY_STATUS = {
    400: BadRequestError,
    401: AuthenticationError,
    402: InsufficientCreditsError,
    403: PermissionDeniedError,
    404: NotFoundError,
    422: ValidationError,
}


def _message_from_detail(detail: Any) -> str:
    """Readable text from FastAPI's ``detail`` (a string, a validation error
    list, or an arbitrary object)."""
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list):
        parts = []
        for item in detail:
            if isinstance(item, Mapping) and "msg" in item:
                loc = ".".join(str(x) for x in item.get("loc", ()) if x != "body")
                parts.append(f"{loc}: {item['msg']}" if loc else str(item["msg"]))
            else:
                parts.append(str(item))
        return "; ".join(parts)
    if isinstance(detail, Mapping):
        for key in ("message", "error"):
            if isinstance(detail.get(key), str):
                return detail[key]
    return json.dumps(detail, default=str)


def parse_retry_after(value: Optional[str]) -> Optional[float]:
    """``Retry-After`` as seconds: either a number or an HTTP date."""
    if not value:
        return None
    value = value.strip()
    try:
        return max(float(value), 0.0)
    except ValueError:
        pass
    try:
        from email.utils import parsedate_to_datetime
        import datetime as _dt

        when = parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=_dt.timezone.utc)
        return max((when - _dt.datetime.now(_dt.timezone.utc)).total_seconds(), 0.0)
    except Exception:  # noqa: BLE001
        return None


def make_status_error(status: int, body: Any, headers: Mapping[str, str]) -> APIError:
    if isinstance(body, Mapping) and "detail" in body:
        message = _message_from_detail(body["detail"])
    elif isinstance(body, str) and body.strip():
        message = body.strip()[:500]
    else:
        message = f"HTTP {status}"

    if status == 429:
        return RateLimitError(
            message,
            status=status,
            body=body,
            headers=headers,
            retry_after=parse_retry_after(headers.get("retry-after")),
        )
    cls = _BY_STATUS.get(status)
    if cls is None:
        cls = InternalServerError if status >= 500 else APIError
    return cls(message, status=status, body=body, headers=headers)
