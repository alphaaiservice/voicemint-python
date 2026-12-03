from __future__ import annotations

import io

import httpx
import pytest

from voicemint import AudioResponse

from .conftest import BASE, json_response

AGENT = {"id": "a1", "name": "Support", "owner_id": "u1"}


def path(req: httpx.Request) -> str:
    return req.url.raw_path.decode().split("?")[0][len("/api/v1"):]


# ── agents ────────────────────────────────────────────────────────────────


def test_agents_list(make_client):
    client, mock, _ = make_client(json_response(200, {"items": [AGENT], "total": 1}))
    out = client.agents.list(limit=10, q="sup")
    assert out["total"] == 1
    assert mock.last.method == "GET"
    assert path(mock.last) == "/agents"
    assert dict(mock.last.url.params) == {"skip": "0", "limit": "10", "q": "sup"}


def test_agents_get(make_client):
    client, mock, _ = make_client(json_response(200, AGENT))
    assert client.agents.get("a1")["name"] == "Support"
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/a1")


def test_agents_create_sends_only_given_fields(make_client):
    client, mock, _ = make_client(json_response(201, AGENT))
    client.agents.create(
        "Support",
        instructions="Be kind",
        llm={"provider": "openai", "model": "gpt-6.1-terra"},
        knowledge_base_ids=["kb1"],
    )
    assert (mock.last.method, path(mock.last)) == ("POST", "/agents")
    assert mock.last_json() == {
        "name": "Support",
        "instructions": "Be kind",
        "llm": {"provider": "openai", "model": "gpt-6.1-terra"},
        "knowledge_base_ids": ["kb1"],
    }


def test_agents_update_is_patch_with_partial_body(make_client):
    client, mock, _ = make_client(json_response(200, AGENT))
    client.agents.update("a1", status="active", greeting="Hi!")
    assert (mock.last.method, path(mock.last)) == ("PATCH", "/agents/a1")
    assert mock.last_json() == {"status": "active", "greeting": "Hi!"}


def test_agents_delete(make_client):
    client, mock, _ = make_client(json_response(200, {"deleted": True}))
    assert client.agents.delete("a1") == {"deleted": True}
    assert (mock.last.method, path(mock.last)) == ("DELETE", "/agents/a1")


def test_agents_chat_new_session(make_client):
    reply = {"session_id": "s1", "reply": "Hello!", "sources": []}
    client, mock, _ = make_client(json_response(200, reply))
    assert client.agents.chat("a1", "Hi") == reply
    assert (mock.last.method, path(mock.last)) == ("POST", "/agents/a1/chat")
    assert mock.last_json() == {"message": "Hi"}


def test_agents_chat_continues_session(make_client):
    client, mock, _ = make_client(json_response(200, {"session_id": "s1", "reply": "ok", "sources": []}))
    client.agents.chat("a1", "And then?", session_id="s1")
    assert mock.last_json() == {"message": "And then?", "session_id": "s1"}


def test_agents_sessions_and_messages(make_client):
    client, mock, _ = make_client(json_response(200, {"items": []}))
    client.agents.sessions("a1")
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/a1/sessions")
    client.agents.session_messages("s1")
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/sessions/s1/messages")


def test_agents_models(make_client):
    client, mock, _ = make_client(json_response(200, {"items": []}))
    client.agents.models()
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/models")


def test_ids_are_escaped(make_client):
    client, mock, _ = make_client(json_response(200, AGENT))
    client.agents.get("a/../b")
    assert path(mock.last) == "/agents/a%2F..%2Fb"


def test_empty_id_rejected(make_client):
    client, _, _ = make_client()
    with pytest.raises(ValueError):
        client.agents.get("")


# ── knowledge ─────────────────────────────────────────────────────────────


def test_knowledge_list_get_create_delete(make_client):
    client, mock, _ = make_client(json_response(200, {"items": []}))
    client.knowledge.list()
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/knowledge")
    client.knowledge.get("kb1")
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/knowledge/kb1")
    client.knowledge.create("Docs", description="Product docs")
    assert (mock.last.method, path(mock.last)) == ("POST", "/agents/knowledge")
    assert mock.last_json() == {"name": "Docs", "description": "Product docs"}
    client.knowledge.create("Docs")
    assert mock.last_json() == {"name": "Docs"}
    client.knowledge.delete("kb1")
    assert (mock.last.method, path(mock.last)) == ("DELETE", "/agents/knowledge/kb1")


def test_knowledge_sources(make_client):
    client, mock, _ = make_client(json_response(202, {"id": "s1", "status": "processing"}))
    client.knowledge.sources("kb1")
    assert (mock.last.method, path(mock.last)) == ("GET", "/agents/knowledge/kb1/sources")
    client.knowledge.add_text("kb1", "FAQ", "Q: ... A: ...")
    assert (mock.last.method, path(mock.last)) == ("POST", "/agents/knowledge/kb1/sources/text")
    assert mock.last_json() == {"title": "FAQ", "text": "Q: ... A: ..."}
    client.knowledge.add_url("kb1", "https://example.com/faq")
    assert path(mock.last) == "/agents/knowledge/kb1/sources/url"
    assert mock.last_json() == {"url": "https://example.com/faq"}
    client.knowledge.delete_source("kb1", "s1")
    assert (mock.last.method, path(mock.last)) == ("DELETE", "/agents/knowledge/kb1/sources/s1")


def test_knowledge_search(make_client):
    client, mock, _ = make_client(json_response(200, {"items": []}))
    client.knowledge.search("kb1", "refund policy", top_k=3)
    assert (mock.last.method, path(mock.last)) == ("POST", "/agents/knowledge/kb1/search")
    assert mock.last_json() == {"query": "refund policy", "top_k": 3}


def test_knowledge_upload_from_path(make_client, tmp_path):
    f = tmp_path / "handbook.pdf"
    f.write_bytes(b"%PDF-1.4 fake")
    client, mock, _ = make_client(json_response(202, {"id": "s1", "status": "processing"}))
    out = client.knowledge.upload_file("kb1", f)
    assert out["status"] == "processing"
    req = mock.last
    assert (req.method, path(req)) == ("POST", "/agents/knowledge/kb1/sources/file")
    assert req.headers["content-type"].startswith("multipart/form-data")
    assert b'name="file"; filename="handbook.pdf"' in req.content
    assert b"Content-Type: application/pdf" in req.content
    assert b"%PDF-1.4 fake" in req.content


def test_knowledge_upload_from_bytes_and_file_object(make_client):
    client, mock, _ = make_client(json_response(202, {"id": "s1"}))
    client.knowledge.upload_file("kb1", b"plain text", filename="notes.txt")
    assert b'filename="notes.txt"' in mock.last.content
    assert b"Content-Type: text/plain" in mock.last.content
    buf = io.BytesIO(b"col1,col2")
    buf.name = "/tmp/data.csv"
    client.knowledge.upload_file("kb1", buf)
    assert b'filename="data.csv"' in mock.last.content
    client.knowledge.upload_file("kb1", ("x.md", b"# hi", "text/markdown"))
    assert b'filename="x.md"' in mock.last.content and b"text/markdown" in mock.last.content


# ── speech ────────────────────────────────────────────────────────────────


def test_text_to_speech_returns_audio_and_headers(make_client, tmp_path):
    audio = httpx.Response(
        200,
        content=b"ID3fakeaudio",
        headers={
            "content-type": "audio/mp3",
            "x-audio-url": "https://storage.example/a.mp3",
            "x-audio-duration": "1.25",
            "x-history-entry-id": "h1",
        },
    )
    client, mock, _ = make_client(audio)
    out = client.text_to_speech.create("Hello", voice="alloy", provider="openai", save_to_history=True)
    req = mock.last
    assert (req.method, path(req)) == ("POST", "/text-to-speech/")
    assert mock.last_json() == {
        "text": "Hello",
        "voice": "alloy",
        "format": "mp3",
        "provider": "openai",
        "save_to_history": True,
    }
    assert isinstance(out, AudioResponse)
    assert out.content == b"ID3fakeaudio"
    assert out.content_type == "audio/mp3"
    assert out.audio_url == "https://storage.example/a.mp3"
    assert out.duration == 1.25
    assert out.history_entry_id == "h1"
    target = tmp_path / "hello.mp3"
    out.write_to_file(target)
    assert target.read_bytes() == b"ID3fakeaudio"


def test_text_to_speech_empty_headers_become_none(make_client):
    client, _, _ = make_client(
        httpx.Response(200, content=b"x", headers={"content-type": "audio/wav", "x-audio-url": "",
                                                    "x-history-entry-id": ""})
    )
    out = client.text_to_speech.create("Hi", format="wav")
    assert out.audio_url is None and out.history_entry_id is None and out.duration is None


def test_speech_to_text_transcribe(make_client):
    result = {"text": "hello world", "language": "en", "confidence": 0.9}
    client, mock, _ = make_client(json_response(200, result))
    out = client.speech_to_text.transcribe(b"RIFFdata", filename="clip.wav", language="en",
                                           include_timestamps=True, save_to_history=False)
    assert out["text"] == "hello world"
    req = mock.last
    assert (req.method, path(req)) == ("POST", "/speech-to-text/transcribe")
    body = req.content
    assert b'name="file"; filename="clip.wav"' in body
    assert b'name="language"\r\n\r\nen' in body
    assert b'name="include_timestamps"\r\n\r\ntrue' in body
    assert b'name="save_to_history"\r\n\r\nfalse' in body
    assert b'name="provider"' not in body


# ── credits ───────────────────────────────────────────────────────────────


def test_credits_balance(make_client):
    client, mock, _ = make_client(json_response(200, {"total_available": 120, "remaining": 100, "bonus": 20}))
    assert client.credits.balance()["total_available"] == 120
    assert (mock.last.method, str(mock.last.url)) == ("GET", f"{BASE}/credits/balance")
