from __future__ import annotations

import json
from typing import Any, Callable, List, Optional, Union

import httpx
import pytest

from voicemint import AsyncVoiceMint, VoiceMint

KEY = "vm_sk_test_abc123"
BASE = "https://api.example.test/api/v1"

Reply = Union[httpx.Response, Exception, Callable[[httpx.Request], httpx.Response]]


def json_response(status: int = 200, body: Any = None, headers: Optional[dict] = None) -> httpx.Response:
    return httpx.Response(status, json=body if body is not None else {}, headers=headers or {})


class Mock:
    """Queue of replies; records every request it receives. The last reply is
    reused once the queue is exhausted."""

    def __init__(self, *replies: Reply) -> None:
        self.replies: List[Reply] = list(replies) or [json_response()]
        self.requests: List[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(reply, Exception):
            raise reply
        if callable(reply) and not isinstance(reply, httpx.Response):
            return reply(request)
        return reply

    async def handle_async(self, request: httpx.Request) -> httpx.Response:
        return self(request)

    @property
    def last(self) -> httpx.Request:
        return self.requests[-1]

    def last_json(self) -> Any:
        return json.loads(self.last.content)


class Sleeps(list):
    def __call__(self, seconds: float) -> None:
        self.append(seconds)


@pytest.fixture
def make_client():
    def _make(*replies: Reply, **kwargs: Any):
        mock = Mock(*replies)
        kwargs.setdefault("api_key", KEY)
        kwargs.setdefault("base_url", BASE)
        client = VoiceMint(http_client=httpx.Client(transport=httpx.MockTransport(mock)), **kwargs)
        sleeps = Sleeps()
        client._sleep = sleeps
        return client, mock, sleeps

    return _make


@pytest.fixture
def make_async_client():
    def _make(*replies: Reply, **kwargs: Any):
        mock = Mock(*replies)
        kwargs.setdefault("api_key", KEY)
        kwargs.setdefault("base_url", BASE)
        transport = httpx.MockTransport(mock.handle_async)
        client = AsyncVoiceMint(http_client=httpx.AsyncClient(transport=transport), **kwargs)
        sleeps = Sleeps()

        async def _sleep(seconds: float) -> None:
            sleeps.append(seconds)

        client._sleep = _sleep
        return client, mock, sleeps

    return _make
