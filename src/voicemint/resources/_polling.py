"""Polling with backoff, shared by every ``wait`` helper, and file downloads."""

from __future__ import annotations

import time
from typing import Any, Callable, Dict, Iterable, Optional
from urllib.parse import urlsplit

from .._errors import NotFoundError, VoiceMintError
from .._ops import Op, Req, Sleep
from .calls import WaitTimeoutError

#: Defaults for ``wait`` helpers: give up after 10 minutes, poll after 2 s,
#: then 3 s, 4.5 s ... never more than 15 s apart.
DEFAULT_TIMEOUT = 600.0
DEFAULT_INTERVAL = 2.0
DEFAULT_MAX_INTERVAL = 15.0
BACKOFF = 1.5

API_PREFIX = "/api/v1/"


class JobFailedError(VoiceMintError):
    """A job finished, but not successfully (``failed`` / ``cancelled``).
    ``job`` is the last status record the API returned."""

    def __init__(self, message: str, job: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.job = job


def status_of(record: Any) -> str:
    if isinstance(record, dict):
        return str(record.get("status", "")).lower()
    return ""


def poll(
    fetch: Callable[[], Op],
    *,
    label: str,
    done: Iterable[str] = ("completed",),
    failed: Iterable[str] = ("failed", "cancelled", "canceled"),
    timeout: float = DEFAULT_TIMEOUT,
    interval: float = DEFAULT_INTERVAL,
    max_interval: float = DEFAULT_MAX_INTERVAL,
    tolerate_not_found: bool = False,
) -> Op:
    """Call ``fetch`` until the record's ``status`` is in ``done`` (returned)
    or ``failed`` (:class:`JobFailedError`). Between polls the delay grows by
    1.5x up to ``max_interval``. :class:`WaitTimeoutError` after ``timeout``
    seconds; it counts the time slept as well as the clock, so a faked sleep
    still ends the loop."""
    done_set = {s.lower() for s in done}
    failed_set = {s.lower() for s in failed}
    delay = max(0.0, float(interval))
    max_interval = max(delay, float(max_interval))
    timeout = float(timeout)
    deadline = time.monotonic() + timeout
    waited = 0.0
    last: Optional[Dict[str, Any]] = None
    while True:
        try:
            record = yield from fetch()
        except NotFoundError:
            if not tolerate_not_found:
                raise
            record = None
        if record is not None:
            last = record
            state = status_of(record)
            if state in done_set:
                return record
            if state in failed_set:
                detail = record.get("error") or record.get("error_message") or record.get("message") or ""
                raise JobFailedError(f"{label} {state}" + (f": {detail}" if detail else ""), record)
        if waited + delay > timeout or time.monotonic() + delay > deadline:
            raise WaitTimeoutError(
                f"{label} did not finish within {timeout:g} s (last status: {status_of(last) or 'unknown'})",
                last,
            )
        yield Sleep(delay)
        waited += delay
        delay = min(delay * BACKOFF, max_interval) if delay else 0.0


def download(client: Any, url: str) -> Op:
    """GET ``url`` and return its bytes.

    - an API path (``/api/v1/...`` or ``/music/...``) or a URL on the API's
      own host is fetched with the API key;
    - any other absolute URL (a signed storage link) is fetched *without*
      it, so the key never leaves VoiceMint.
    """
    if not url:
        raise ValueError("download needs a URL")
    if url.startswith(("http://", "https://")):
        base = urlsplit(client.base_url)
        target = urlsplit(url)
        if (target.scheme, target.netloc) != (base.scheme, base.netloc):
            response = yield Req("GET", url, auth=False, headers={"Accept": "*/*"})
            return response.content
        path = url
    else:
        path = url[len(API_PREFIX) - 1 :] if url.startswith(API_PREFIX) else url
    response = yield Req("GET", path, raw=True, headers={"Accept": "*/*"})
    return response.content
