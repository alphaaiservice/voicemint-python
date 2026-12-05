from __future__ import annotations

import httpx
import pytest

from voicemint import APIConnectionError, InternalServerError, NotFoundError, RateLimitError
from voicemint._client import MAX_BACKOFF, MAX_RETRY_AFTER

from .conftest import json_response

OK = json_response(200, {"ok": True})


def err(status, headers=None):
    return json_response(status, {"detail": f"error {status}"}, headers)


@pytest.mark.parametrize("method", ["GET", "HEAD", "PUT", "DELETE"])
def test_5xx_retried_for_idempotent_methods(make_client, method):
    client, mock, sleeps = make_client(err(503), err(500), OK)
    client.request(method, "/agents")
    assert len(mock.requests) == 3
    assert len(sleeps) == 2
    # exponential: second wait is longer than the first (jitter is +-25%)
    assert 0 < sleeps[0] < sleeps[1] <= MAX_BACKOFF * 1.25


@pytest.mark.parametrize("method", ["POST", "PATCH"])
def test_5xx_never_retried_for_post_or_patch(make_client, method):
    client, mock, sleeps = make_client(err(500), OK)
    with pytest.raises(InternalServerError):
        client.request(method, "/agents/a1/chat", json={"message": "hi"})
    assert len(mock.requests) == 1
    assert sleeps == []


def test_post_chat_5xx_not_retried_via_resource(make_client):
    client, mock, _ = make_client(err(503), OK)
    with pytest.raises(InternalServerError):
        client.agents.chat("a1", "hi")
    assert len(mock.requests) == 1


def test_gives_up_after_max_retries(make_client):
    client, mock, sleeps = make_client(err(502), max_retries=2)
    with pytest.raises(InternalServerError):
        client.request("GET", "/agents")
    assert len(mock.requests) == 3
    assert len(sleeps) == 2


def test_max_retries_zero_disables_retries(make_client):
    client, mock, _ = make_client(err(503), OK, max_retries=0)
    with pytest.raises(InternalServerError):
        client.request("GET", "/agents")
    assert len(mock.requests) == 1


def test_429_honours_retry_after_even_for_post(make_client):
    client, mock, sleeps = make_client(err(429, {"Retry-After": "7"}), OK)
    out = client.request("POST", "/agents/a1/chat", json={"message": "hi"})
    assert out == {"ok": True}
    assert len(mock.requests) == 2
    assert sleeps == [7.0]
    # the retried POST carries the same body
    assert mock.requests[0].content == mock.requests[1].content


def test_429_retry_after_is_capped(make_client):
    client, _, sleeps = make_client(err(429, {"Retry-After": "3600"}), OK)
    client.request("GET", "/agents")
    assert sleeps == [MAX_RETRY_AFTER]


def test_429_without_retry_after_uses_backoff(make_client):
    client, _, sleeps = make_client(err(429), OK)
    client.request("GET", "/agents")
    assert len(sleeps) == 1 and 0 < sleeps[0] <= 1


def test_429_http_date_retry_after(make_client):
    client, _, sleeps = make_client(err(429, {"Retry-After": "Wed, 21 Oct 2015 07:28:00 GMT"}), OK)
    client.request("GET", "/agents")
    assert sleeps == [0.0]  # a date in the past means "now"


def test_429_exhausted_raises_rate_limit_error(make_client):
    client, mock, _ = make_client(err(429, {"Retry-After": "1"}))
    with pytest.raises(RateLimitError) as info:
        client.request("POST", "/agents/a1/chat", json={"message": "hi"})
    assert info.value.retry_after == 1.0
    assert len(mock.requests) == 3


def test_4xx_other_than_429_not_retried(make_client):
    client, mock, _ = make_client(err(404), OK)
    with pytest.raises(NotFoundError):
        client.request("GET", "/agents/missing")
    assert len(mock.requests) == 1


def test_connection_error_retried_for_get(make_client):
    client, mock, sleeps = make_client(httpx.ConnectError("reset"), OK)
    assert client.request("GET", "/agents") == {"ok": True}
    assert len(mock.requests) == 2
    assert len(sleeps) == 1


def test_connection_error_not_retried_for_post(make_client):
    client, mock, _ = make_client(httpx.ConnectError("reset"), OK)
    with pytest.raises(APIConnectionError):
        client.request("POST", "/agents", json={"name": "x"})
    assert len(mock.requests) == 1


def test_multipart_upload_resent_on_429(make_client, tmp_path):
    f = tmp_path / "doc.txt"
    f.write_bytes(b"hello knowledge")
    client, mock, _ = make_client(err(429, {"Retry-After": "0"}), json_response(202, {"id": "s1"}))
    client.knowledge.upload_file("kb1", f)
    assert len(mock.requests) == 2
    assert b"hello knowledge" in mock.requests[1].content
