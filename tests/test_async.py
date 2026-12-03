from __future__ import annotations

import asyncio

import httpx
import pytest

import voicemint
from voicemint import AsyncVoiceMint, AudioResponse, InternalServerError, NotFoundError

from .conftest import KEY, json_response


def run(coro):
    return asyncio.run(coro)


def test_async_headers_and_chat(make_async_client):
    client, mock, _ = make_async_client(json_response(200, {"session_id": "s1", "reply": "hey", "sources": []}))
    out = run(client.agents.chat("a1", "Hi", session_id="s0"))
    assert out["reply"] == "hey"
    assert mock.last.headers["authorization"] == f"Bearer {KEY}"
    assert mock.last.headers["user-agent"] == f"voicemint-python/{voicemint.__version__}"
    assert mock.last.url.path == "/api/v1/agents/a1/chat"
    assert mock.last_json() == {"message": "Hi", "session_id": "s0"}


def test_async_resources_paths(make_async_client):
    client, mock, _ = make_async_client(json_response(200, {"items": [], "total": 0}))

    async def go():
        await client.agents.list()
        await client.agents.create("A")
        await client.agents.update("a1", name="B")
        await client.agents.delete("a1")
        await client.agents.get("a1")
        await client.agents.sessions("a1")
        await client.agents.session_messages("s1")
        await client.agents.models()
        await client.knowledge.list()
        await client.knowledge.create("K")
        await client.knowledge.get("kb1")
        await client.knowledge.sources("kb1")
        await client.knowledge.add_text("kb1", "t", "x")
        await client.knowledge.add_url("kb1", "https://e.x")
        await client.knowledge.upload_file("kb1", b"x", filename="a.txt")
        await client.knowledge.search("kb1", "q")
        await client.knowledge.delete_source("kb1", "s1")
        await client.knowledge.delete("kb1")
        await client.credits.balance()
        await client.speech_to_text.transcribe(b"x", filename="a.wav")

    run(go())
    seen = [(r.method, r.url.path[len("/api/v1"):]) for r in mock.requests]
    assert seen == [
        ("GET", "/agents"),
        ("POST", "/agents"),
        ("PATCH", "/agents/a1"),
        ("DELETE", "/agents/a1"),
        ("GET", "/agents/a1"),
        ("GET", "/agents/a1/sessions"),
        ("GET", "/agents/sessions/s1/messages"),
        ("GET", "/agents/models"),
        ("GET", "/agents/knowledge"),
        ("POST", "/agents/knowledge"),
        ("GET", "/agents/knowledge/kb1"),
        ("GET", "/agents/knowledge/kb1/sources"),
        ("POST", "/agents/knowledge/kb1/sources/text"),
        ("POST", "/agents/knowledge/kb1/sources/url"),
        ("POST", "/agents/knowledge/kb1/sources/file"),
        ("POST", "/agents/knowledge/kb1/search"),
        ("DELETE", "/agents/knowledge/kb1/sources/s1"),
        ("DELETE", "/agents/knowledge/kb1"),
        ("GET", "/credits/balance"),
        ("POST", "/speech-to-text/transcribe"),
    ]


def test_async_tts(make_async_client):
    client, mock, _ = make_async_client(
        httpx.Response(200, content=b"OggS", headers={"content-type": "audio/ogg"})
    )
    out = run(client.text_to_speech.create("Hi", format="ogg"))
    assert isinstance(out, AudioResponse) and out.content == b"OggS"
    assert mock.last.url.path == "/api/v1/text-to-speech/"


def test_async_retries_get_not_post(make_async_client):
    client, mock, sleeps = make_async_client(json_response(503, {"detail": "down"}), json_response(200, {"ok": 1}))
    assert run(client.request("GET", "/agents")) == {"ok": 1}
    assert len(mock.requests) == 2 and len(sleeps) == 1

    client, mock, sleeps = make_async_client(json_response(503, {"detail": "down"}), json_response(200, {}))
    with pytest.raises(InternalServerError):
        run(client.request("POST", "/agents", json={"name": "x"}))
    assert len(mock.requests) == 1 and sleeps == []


def test_async_429_retry_after(make_async_client):
    client, mock, sleeps = make_async_client(
        json_response(429, {"detail": "slow down"}, {"Retry-After": "2"}), json_response(200, {"ok": 1})
    )
    run(client.agents.chat("a1", "hi"))
    assert sleeps == [2.0] and len(mock.requests) == 2


def test_async_error_mapping(make_async_client):
    client, _, _ = make_async_client(json_response(404, {"detail": "Agent not found"}))
    with pytest.raises(NotFoundError, match="Agent not found"):
        run(client.agents.get("nope"))


def test_async_env_key(monkeypatch):
    monkeypatch.setenv("VOICEMINT_API_KEY", "vm_sk_test_env")
    client = AsyncVoiceMint()
    assert client.api_key == "vm_sk_test_env"
    run(client.aclose())
