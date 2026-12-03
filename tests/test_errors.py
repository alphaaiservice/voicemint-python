from __future__ import annotations

import httpx
import pytest

from voicemint import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InsufficientCreditsError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ValidationError,
)

from .conftest import json_response


@pytest.mark.parametrize(
    "status,cls",
    [
        (400, BadRequestError),
        (401, AuthenticationError),
        (402, InsufficientCreditsError),
        (403, PermissionDeniedError),
        (404, NotFoundError),
        (409, APIError),
        (413, APIError),
        (422, ValidationError),
        (429, RateLimitError),
        (500, InternalServerError),
        (503, InternalServerError),
    ],
)
def test_status_maps_to_error_class(make_client, status, cls):
    client, _, _ = make_client(json_response(status, {"detail": "nope"}), max_retries=0)
    with pytest.raises(cls) as info:
        client.request("POST", "/x")
    err = info.value
    assert isinstance(err, APIError)
    assert type(err) is cls
    assert err.status == status
    assert err.message == "nope"
    assert err.body == {"detail": "nope"}


def test_402_message_and_body(make_client):
    client, _, _ = make_client(json_response(402, {"detail": "Insufficient credits. Need 3 credits."}))
    with pytest.raises(InsufficientCreditsError) as info:
        client.agents.chat("a1", "hi")
    assert info.value.message == "Insufficient credits. Need 3 credits."
    assert "402" in str(info.value)


def test_422_validation_detail_list_is_readable(make_client):
    detail = [
        {"loc": ["body", "message"], "msg": "Field required", "type": "missing"},
        {"loc": ["query", "limit"], "msg": "Input should be less than or equal to 200", "type": "x"},
    ]
    client, _, _ = make_client(json_response(422, {"detail": detail}))
    with pytest.raises(ValidationError) as info:
        client.request("POST", "/agents/a1/chat", json={})
    assert info.value.message == (
        "message: Field required; query.limit: Input should be less than or equal to 200"
    )
    assert info.value.body["detail"] == detail


def test_dict_detail(make_client):
    detail = {"error": "Unsupported language", "language": "xx"}
    client, _, _ = make_client(json_response(400, {"detail": detail}))
    with pytest.raises(BadRequestError) as info:
        client.request("POST", "/speech-to-text/transcribe")
    assert info.value.message == "Unsupported language"


def test_non_json_error_body(make_client):
    client, _, _ = make_client(httpx.Response(502, text="Bad Gateway", headers={"content-type": "text/html"}))
    with pytest.raises(InternalServerError) as info:
        client.request("POST", "/x")
    assert info.value.message == "Bad Gateway"
    assert info.value.body == "Bad Gateway"


def test_rate_limit_error_carries_retry_after(make_client):
    client, _, _ = make_client(
        json_response(429, {"detail": "Rate limit exceeded for this API key"}, {"Retry-After": "60"}),
        max_retries=0,
    )
    with pytest.raises(RateLimitError) as info:
        client.request("GET", "/agents")
    assert info.value.retry_after == 60.0
    assert info.value.headers["retry-after"] == "60"


def test_403_blocked_route(make_client):
    client, _, _ = make_client(json_response(403, {"detail": "This endpoint is not available with an API key"}))
    with pytest.raises(PermissionDeniedError, match="not available with an API key"):
        client.request("POST", "/credits/purchase")


def test_connection_error(make_client):
    client, _, _ = make_client(httpx.ConnectError("refused"), max_retries=0)
    with pytest.raises(APIConnectionError) as info:
        client.request("GET", "/agents")
    assert not isinstance(info.value, APITimeoutError)


def test_timeout_error(make_client):
    client, _, _ = make_client(httpx.ReadTimeout("slow"), max_retries=0)
    with pytest.raises(APITimeoutError):
        client.request("GET", "/agents")
