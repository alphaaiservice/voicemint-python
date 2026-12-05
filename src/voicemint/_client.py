"""HTTP clients: auth, base URL, error mapping and retries."""

from __future__ import annotations

import asyncio
import os
import random
import time
from typing import Any, Dict, Mapping, Optional, Union

import httpx

from ._errors import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    RateLimitError,
    VoiceMintError,
    make_status_error,
)
from ._version import __version__

DEFAULT_BASE_URL = "https://voicemint-api.alphaaiservice.com/api/v1"
DEV_BASE_URL = "https://voicemint-api.alphaaidev.cloud/api/v1"
DEFAULT_TIMEOUT = 60.0
DEFAULT_MAX_RETRIES = 2

#: Longest we will wait on a 429's Retry-After before trying again.
MAX_RETRY_AFTER = 60.0
#: Exponential backoff for 5xx / connection errors: 0.5s, 1s, 2s ... up to 8s.
INITIAL_BACKOFF = 0.5
MAX_BACKOFF = 8.0

IDEMPOTENT_METHODS = frozenset({"GET", "HEAD", "PUT", "DELETE", "OPTIONS"})

USER_AGENT = f"voicemint-python/{__version__}"

Timeout = Union[float, httpx.Timeout, None]


def _clean(mapping: Optional[Mapping[str, Any]]) -> Optional[Dict[str, Any]]:
    """Drop ``None`` values so optional arguments are simply not sent."""
    if mapping is None:
        return None
    return {k: v for k, v in mapping.items() if v is not None}


class _BaseClient:
    def __init__(
        self,
        *,
        api_key: Optional[str],
        base_url: Optional[str],
        timeout: Timeout,
        max_retries: int,
        default_headers: Optional[Mapping[str, str]],
    ) -> None:
        api_key = api_key or os.environ.get("VOICEMINT_API_KEY")
        if not api_key:
            raise VoiceMintError(
                "No API key. Pass api_key=... or set the VOICEMINT_API_KEY environment variable."
            )
        self.api_key = api_key
        self.base_url = (base_url or os.environ.get("VOICEMINT_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max(int(max_retries), 0)
        self._default_headers = dict(default_headers or {})

    # -- building requests -------------------------------------------------

    def _url(self, path: str) -> str:
        if path.startswith(("http://", "https://")):
            return path
        return f"{self.base_url}/{path.lstrip('/')}"

    def _headers(self, extra: Optional[Mapping[str, str]]) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        }
        headers.update(self._default_headers)
        if extra:
            headers.update(extra)
        return headers

    # -- responses ---------------------------------------------------------

    @staticmethod
    def _body(response: httpx.Response) -> Any:
        if not response.content:
            return None
        ctype = response.headers.get("content-type", "")
        if "json" in ctype:
            try:
                return response.json()
            except ValueError:
                return response.text
        if ctype.startswith("text/"):
            return response.text
        return response.content

    def _parse(self, response: httpx.Response, raw: bool) -> Any:
        if raw:
            return response
        return self._body(response)

    def _error(self, response: httpx.Response) -> APIError:
        return make_status_error(response.status_code, self._body(response), response.headers)

    # -- retries -----------------------------------------------------------

    @staticmethod
    def _backoff(attempt: int) -> float:
        delay = min(INITIAL_BACKOFF * (2 ** attempt), MAX_BACKOFF)
        return delay * random.uniform(0.75, 1.25)

    def _status_retry_delay(self, method: str, attempt: int, error: APIError) -> Optional[float]:
        """Seconds to wait before retrying after an error status, or ``None``.

        429 is retried for every method (the limit is checked before the
        endpoint runs, so nothing happened). 5xx is retried only for
        idempotent methods: a POST may already have done its work (and
        charged credits) before failing.
        """
        if attempt >= self.max_retries:
            return None
        if isinstance(error, RateLimitError):
            wait = error.retry_after if error.retry_after is not None else self._backoff(attempt)
            return min(wait, MAX_RETRY_AFTER)
        if error.status >= 500 and method in IDEMPOTENT_METHODS:
            return self._backoff(attempt)
        return None

    def _connection_retry_delay(self, method: str, attempt: int) -> Optional[float]:
        if attempt >= self.max_retries or method not in IDEMPOTENT_METHODS:
            return None
        return self._backoff(attempt)

    @staticmethod
    def _connection_error(exc: Exception) -> APIConnectionError:
        if isinstance(exc, httpx.TimeoutException):
            return APITimeoutError(f"Request timed out: {exc}")
        return APIConnectionError(f"Connection error: {exc}")


class VoiceMint(_BaseClient):
    """Synchronous VoiceMint client.

    >>> from voicemint import VoiceMint
    >>> client = VoiceMint()  # reads VOICEMINT_API_KEY
    >>> client.agents.chat("agent_id", "Hello!")["reply"]
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: Optional[Mapping[str, str]] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=default_headers,
        )
        self._owns_http = http_client is None
        self._http = http_client or httpx.Client(timeout=timeout)
        self._sleep = time.sleep

        from .resources import (
            Agents,
            Audio,
            Calls,
            Campaigns,
            Credits,
            Image,
            Jobs,
            Knowledge,
            LiveSessions,
            Meet,
            Music,
            Numbers,
            SpeechToText,
            Telephony,
            TextToSpeech,
            Translation,
            Video,
            Voices,
        )

        self.agents = Agents(self)
        self.knowledge = Knowledge(self)
        self.text_to_speech = TextToSpeech(self)
        self.speech_to_text = SpeechToText(self)
        self.credits = Credits(self)
        self.calls = Calls(self)
        self.numbers = Numbers(self)
        self.telephony = Telephony(self)
        self.campaigns = Campaigns(self)
        self.live_sessions = LiveSessions(self)
        # Voice Lab, Music, Video, Image, Meet (0.3.0)
        self.voices = Voices(self)
        self.translation = Translation(self)
        self.audio = Audio(self)
        self.music = Music(self)
        self.video = Video(self)
        self.image = Image(self)
        self.jobs = Jobs(self)
        self.meet = Meet(self)

    def request(
        self,
        method: str,
        path: str,
        *,
        json: Any = None,
        params: Optional[Mapping[str, Any]] = None,
        files: Any = None,
        data: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Timeout = None,
        raw: bool = False,
    ) -> Any:
        """Call any endpoint of the API.

        ``path`` is relative to the base URL (``/agents``, ``/credits/balance``).
        ``json`` is sent as a JSON body; ``files`` (httpx's format, e.g.
        ``{"file": ("a.pdf", b"...", "application/pdf")}``) and ``data``
        (form fields) as multipart. Returns the parsed JSON, ``bytes`` for
        binary responses (audio), ``str`` for text, ``None`` for an empty
        body — or the ``httpx.Response`` itself when ``raw=True``.
        """
        method = method.upper()
        url = self._url(path)
        req_headers = self._headers(headers)
        req_params = _clean(params)
        attempt = 0
        while True:
            try:
                response = self._http.request(
                    method,
                    url,
                    json=json,
                    params=req_params,
                    files=files,
                    data=_clean(data),
                    headers=req_headers,
                    timeout=timeout if timeout is not None else self.timeout,
                )
            except httpx.TransportError as exc:
                delay = self._connection_retry_delay(method, attempt)
                if delay is None:
                    raise self._connection_error(exc) from exc
                self._sleep(delay)
                attempt += 1
                continue

            if response.status_code < 400:
                return self._parse(response, raw)
            error = self._error(response)
            delay = self._status_retry_delay(method, attempt, error)
            if delay is None:
                raise error
            response.close()
            self._sleep(delay)
            attempt += 1

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> "VoiceMint":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


class AsyncVoiceMint(_BaseClient):
    """Asyncio VoiceMint client; same surface as :class:`VoiceMint`, every
    method is awaited."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: Optional[Mapping[str, str]] = None,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=default_headers,
        )
        self._owns_http = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout)
        self._sleep = asyncio.sleep

        from .resources import (
            AsyncAgents,
            AsyncAudio,
            AsyncCalls,
            AsyncCampaigns,
            AsyncCredits,
            AsyncImage,
            AsyncJobs,
            AsyncKnowledge,
            AsyncLiveSessions,
            AsyncMeet,
            AsyncMusic,
            AsyncNumbers,
            AsyncSpeechToText,
            AsyncTelephony,
            AsyncTextToSpeech,
            AsyncTranslation,
            AsyncVideo,
            AsyncVoices,
        )

        self.agents = AsyncAgents(self)
        self.knowledge = AsyncKnowledge(self)
        self.text_to_speech = AsyncTextToSpeech(self)
        self.speech_to_text = AsyncSpeechToText(self)
        self.credits = AsyncCredits(self)
        self.calls = AsyncCalls(self)
        self.numbers = AsyncNumbers(self)
        self.telephony = AsyncTelephony(self)
        self.campaigns = AsyncCampaigns(self)
        self.live_sessions = AsyncLiveSessions(self)
        # Voice Lab, Music, Video, Image, Meet (0.3.0)
        self.voices = AsyncVoices(self)
        self.translation = AsyncTranslation(self)
        self.audio = AsyncAudio(self)
        self.music = AsyncMusic(self)
        self.video = AsyncVideo(self)
        self.image = AsyncImage(self)
        self.jobs = AsyncJobs(self)
        self.meet = AsyncMeet(self)

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: Any = None,
        params: Optional[Mapping[str, Any]] = None,
        files: Any = None,
        data: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Timeout = None,
        raw: bool = False,
    ) -> Any:
        """Async twin of :meth:`VoiceMint.request`."""
        method = method.upper()
        url = self._url(path)
        req_headers = self._headers(headers)
        req_params = _clean(params)
        attempt = 0
        while True:
            try:
                response = await self._http.request(
                    method,
                    url,
                    json=json,
                    params=req_params,
                    files=files,
                    data=_clean(data),
                    headers=req_headers,
                    timeout=timeout if timeout is not None else self.timeout,
                )
            except httpx.TransportError as exc:
                delay = self._connection_retry_delay(method, attempt)
                if delay is None:
                    raise self._connection_error(exc) from exc
                await self._sleep(delay)
                attempt += 1
                continue

            if response.status_code < 400:
                return self._parse(response, raw)
            error = self._error(response)
            delay = self._status_retry_delay(method, attempt, error)
            if delay is None:
                raise error
            await response.aclose()
            await self._sleep(delay)
            attempt += 1

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> "AsyncVoiceMint":
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.aclose()
