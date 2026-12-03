from __future__ import annotations

import httpx
import pytest

import voicemint
from voicemint import DEFAULT_BASE_URL, VoiceMint, VoiceMintError

from .conftest import BASE, KEY, Mock, json_response


def test_sends_auth_user_agent_and_accept(make_client):
    client, mock, _ = make_client(json_response(200, {"ok": True}))
    client.request("GET", "/agents")
    req = mock.last
    assert req.headers["authorization"] == f"Bearer {KEY}"
    assert req.headers["user-agent"] == f"voicemint-python/{voicemint.__version__}"
    assert req.headers["accept"] == "application/json"
    assert "x-app-id" not in req.headers
    assert "cookie" not in req.headers


def test_version_is_0_2_0_and_matches_pyproject():
    import pathlib
    import re

    assert voicemint.__version__ == "0.2.0"
    pyproject = (pathlib.Path(__file__).parent.parent / "pyproject.toml").read_text()
    assert re.search(r'^version = "([^"]+)"', pyproject, re.M).group(1) == voicemint.__version__


def test_base_url_join_and_trailing_slashes(make_client):
    client, mock, _ = make_client(base_url=BASE + "/")
    client.request("GET", "agents")
    assert str(mock.last.url) == f"{BASE}/agents"
    client.request("GET", "/text-to-speech/")
    assert str(mock.last.url) == f"{BASE}/text-to-speech/"


def test_default_base_url_is_production(monkeypatch):
    monkeypatch.delenv("VOICEMINT_BASE_URL", raising=False)
    client = VoiceMint(api_key=KEY)
    assert client.base_url == DEFAULT_BASE_URL == "https://voicemint-api.alphaaiservice.com/api/v1"


def test_base_url_from_env(monkeypatch):
    monkeypatch.setenv("VOICEMINT_BASE_URL", "https://voicemint-api.alphaaidev.cloud/api/v1/")
    client = VoiceMint(api_key=KEY)
    assert client.base_url == "https://voicemint-api.alphaaidev.cloud/api/v1"


def test_api_key_from_env(monkeypatch):
    monkeypatch.setenv("VOICEMINT_API_KEY", "vm_sk_live_fromenv")
    mock = Mock(json_response(200, {}))
    client = VoiceMint(base_url=BASE, http_client=httpx.Client(transport=httpx.MockTransport(mock)))
    client.request("GET", "/agents")
    assert mock.last.headers["authorization"] == "Bearer vm_sk_live_fromenv"


def test_explicit_key_wins_over_env(monkeypatch):
    monkeypatch.setenv("VOICEMINT_API_KEY", "vm_sk_live_fromenv")
    assert VoiceMint(api_key="vm_sk_test_explicit").api_key == "vm_sk_test_explicit"


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("VOICEMINT_API_KEY", raising=False)
    with pytest.raises(VoiceMintError, match="VOICEMINT_API_KEY"):
        VoiceMint()


def test_request_escape_hatch_params_json_and_none_dropped(make_client):
    client, mock, _ = make_client(json_response(200, {"x": 1}))
    out = client.request("post", "/music-generation/generate", json={"prompt": "lofi"}, params={"a": 1, "b": None})
    assert out == {"x": 1}
    assert mock.last.method == "POST"
    assert mock.last.url.params["a"] == "1"
    assert "b" not in mock.last.url.params
    assert mock.last_json() == {"prompt": "lofi"}


def test_request_escape_hatch_multipart(make_client):
    client, mock, _ = make_client(json_response(200, {}))
    client.request(
        "POST", "/voice-cloning/clone", files={"file": ("a.wav", b"RIFF", "audio/wav")}, data={"name": "Me"}
    )
    ctype = mock.last.headers["content-type"]
    assert ctype.startswith("multipart/form-data")
    assert b'name="name"' in mock.last.content and b"Me" in mock.last.content
    assert b'filename="a.wav"' in mock.last.content


def test_request_returns_bytes_text_none_and_raw(make_client):
    client, _, _ = make_client(
        httpx.Response(200, content=b"\x00\x01", headers={"content-type": "audio/mpeg"}),
        httpx.Response(200, text="hello", headers={"content-type": "text/plain"}),
        httpx.Response(204),
        httpx.Response(200, json={"a": 1}),
    )
    assert client.request("GET", "/a") == b"\x00\x01"
    assert client.request("GET", "/b") == "hello"
    assert client.request("DELETE", "/c") is None
    raw = client.request("GET", "/d", raw=True)
    assert isinstance(raw, httpx.Response) and raw.json() == {"a": 1}


def test_default_headers_and_per_request_headers(make_client):
    client, mock, _ = make_client(default_headers={"X-Trace": "t1"})
    client.request("GET", "/agents", headers={"X-Other": "o"})
    assert mock.last.headers["x-trace"] == "t1"
    assert mock.last.headers["x-other"] == "o"


def test_context_manager_closes_owned_client():
    with VoiceMint(api_key=KEY) as client:
        http = client._http
    assert http.is_closed


def test_context_manager_leaves_injected_client_open():
    http = httpx.Client()
    with VoiceMint(api_key=KEY, http_client=http):
        pass
    assert not http.is_closed
    http.close()
