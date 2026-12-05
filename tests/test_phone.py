"""Phone calls, numbers, telephony providers, campaigns and live-session tokens."""

from __future__ import annotations

import asyncio
import json
from datetime import date

import pytest

from voicemint import InternalServerError, NotFoundError, PermissionDeniedError, WaitTimeoutError

from .conftest import json_response

PREFIX = "/api/v1"


def at(request):
    return request.method, request.url.path[len(PREFIX):]


def query(request):
    return dict(request.url.params)


# ── calls ────────────────────────────────────────────────────────────────────


def test_calls_create_sends_only_given_fields(make_client):
    placed = {"call_id": "c1", "status": "ringing", "credits_reserved": 50}
    client, mock, _ = make_client(json_response(201, placed))
    assert client.calls.create("a1", "+919876543210") == placed
    assert at(mock.last) == ("POST", "/agents/calls")
    assert mock.last_json() == {"agent_id": "a1", "to": "+919876543210"}

    client.calls.create("a1", "+919876543210", from_number_id="n1", variables={"name": "Asha"})
    assert mock.last_json() == {
        "agent_id": "a1",
        "to": "+919876543210",
        "from_number_id": "n1",
        "variables": {"name": "Asha"},
    }


def test_calls_create_not_retried_on_5xx_but_on_429(make_client):
    client, mock, _ = make_client(json_response(502, {"detail": "boom"}))
    with pytest.raises(InternalServerError):
        client.calls.create("a1", "+1")
    assert len(mock.requests) == 1

    client, mock, sleeps = make_client(
        json_response(429, {"detail": "slow"}, {"retry-after": "2"}), json_response(201, {"call_id": "c2"})
    )
    assert client.calls.create("a1", "+1")["call_id"] == "c2"
    assert len(mock.requests) == 2
    assert sleeps == [2.0]


def test_calls_get_and_list(make_client):
    client, mock, _ = make_client(json_response(200, {"id": "c1", "status": "ended"}))
    assert client.calls.get("c1")["status"] == "ended"
    assert at(mock.last) == ("GET", "/agents/calls/c1")

    client.calls.list(agent_id="a1", status="ended", date_from=date(2026, 12, 1), limit=10)
    assert at(mock.last) == ("GET", "/agents/calls")
    assert query(mock.last) == {
        "agent_id": "a1",
        "status": "ended",
        "date_from": "2026-12-01",
        "skip": "0",
        "limit": "10",
    }


def test_calls_wait_polls_until_terminal(make_client):
    client, mock, sleeps = make_client(
        json_response(404, {"detail": "Call not found"}),
        json_response(200, {"id": "c1", "status": "ringing"}),
        json_response(200, {"id": "c1", "status": "in_progress"}),
        json_response(200, {"id": "c1", "status": "ended"}),
    )
    assert client.calls.wait("c1", interval=1)["status"] == "ended"
    assert len(mock.requests) == 4
    assert sleeps == [1, 1, 1]


def test_calls_wait_times_out(make_client):
    client, _, sleeps = make_client(json_response(200, {"id": "c1", "status": "ringing"}))
    with pytest.raises(WaitTimeoutError) as err:
        client.calls.wait("c1", timeout=3, interval=1)
    assert err.value.last == {"id": "c1", "status": "ringing"}
    assert sleeps == [1, 1, 1]


def test_calls_wait_passes_other_errors(make_client):
    client, _, _ = make_client(json_response(403, {"detail": "no"}))
    with pytest.raises(PermissionDeniedError):
        client.calls.wait("c1", interval=1)


# ── numbers and providers ────────────────────────────────────────────────────


def test_numbers(make_client):
    client, mock, _ = make_client(json_response(200, {"items": [], "purchase_enabled": True}))
    client.numbers.list()
    assert at(mock.last) == ("GET", "/agents/numbers")

    client.numbers.search("IN", "Mobile", contains="98", provider="plivo")
    assert at(mock.last) == ("GET", "/agents/numbers/available")
    assert query(mock.last) == {"country": "IN", "kind": "Mobile", "contains": "98", "provider": "plivo"}
    client.numbers.search()
    assert query(mock.last) == {"country": "US", "kind": "Local"}

    client.numbers.buy("+14155550100", "twilio", "a1")
    assert at(mock.last) == ("POST", "/agents/numbers")
    assert mock.last_json() == {"number": "+14155550100", "provider": "twilio", "agent_id": "a1"}

    client.numbers.assign("n1", "a2")
    assert at(mock.last) == ("PATCH", "/agents/numbers/n1")
    assert mock.last_json() == {"agent_id": "a2"}
    client.numbers.assign("n1", None)
    assert mock.last_json() == {"agent_id": None}

    client.numbers.release("n1")
    assert at(mock.last) == ("DELETE", "/agents/numbers/n1")


def test_telephony_providers(make_client):
    body = {"items": [{"id": "plivo", "can_buy": True}], "purchase_enabled": False}
    client, mock, _ = make_client(json_response(200, body))
    assert client.telephony.providers() == body
    assert at(mock.last) == ("GET", "/agents/telephony/providers")


# ── campaigns ────────────────────────────────────────────────────────────────


def test_campaigns_create_uploads_csv_and_settings(make_client):
    client, mock, _ = make_client(json_response(201, {"id": "k1", "status": "draft"}))
    settings = {"name": "Renewals", "agent_id": "a1", "concurrency": 2, "from_number": None}
    client.campaigns.create(b"name,phone\nAsha,+919876543210\n", settings, filename="renewals.csv")
    assert at(mock.last) == ("POST", "/agents/campaigns")
    body = mock.last.content
    assert mock.last.headers["content-type"].startswith("multipart/form-data")
    assert b'name="file"; filename="renewals.csv"' in body
    assert b"Content-Type: text/csv" in body
    assert b"Asha,+919876543210" in body
    # settings travel as one JSON form field, without the None values
    part = body.split(b'name="settings"')[1].split(b"\r\n\r\n", 1)[1].split(b"\r\n--", 1)[0]
    assert json.loads(part) == {"name": "Renewals", "agent_id": "a1", "concurrency": 2}


def test_campaigns_other_calls(make_client):
    client, mock, _ = make_client(json_response(200, {"id": "k1"}))
    client.campaigns.preview(b"name,phone\n")
    assert at(mock.last) == ("POST", "/agents/campaigns/preview")
    assert b'filename="contacts.csv"' in mock.last.content

    client.campaigns.get("k1")
    assert at(mock.last) == ("GET", "/agents/campaigns/k1")
    client.campaigns.list(status="running")
    assert query(mock.last) == {"status": "running", "skip": "0", "limit": "50"}
    for action in ("start", "pause", "resume", "cancel", "skip-next"):
        client.campaigns.action("k1", action)
        assert at(mock.last) == ("POST", f"/agents/campaigns/k1/{action}")
    with pytest.raises(ValueError):
        client.campaigns.action("k1", "explode")
    client.campaigns.contacts("k1", status="failed")
    assert at(mock.last) == ("GET", "/agents/campaigns/k1/contacts")
    client.campaigns.delete("k1")
    assert at(mock.last) == ("DELETE", "/agents/campaigns/k1")


def test_campaigns_from_json_contacts_with_an_idempotency_key(make_client):
    client, mock, _ = make_client(json_response(201, {"id": "k1", "status": "draft"}))
    contacts = [{"phone": "+919876543210", "name": "Asha", "variables": {"plan": "gold"}, "language": "hi-IN"}]
    client.campaigns.create_from_contacts({"name": "API", "agent_id": "a1", "from_number": None}, contacts,
                                          idempotency_key="order-77")
    assert at(mock.last) == ("POST", "/agents/campaigns/json")
    assert mock.last.headers["idempotency-key"] == "order-77"
    assert mock.last_json() == {"name": "API", "agent_id": "a1", "contacts": contacts}

    client.campaigns.add_contacts("k1", [{"phone": "+919876543211"}], default_country="+1")
    assert at(mock.last) == ("POST", "/agents/campaigns/k1/contacts")
    assert "idempotency-key" not in mock.last.headers
    assert mock.last_json() == {"contacts": [{"phone": "+919876543211"}], "default_country": "+1"}

    client.campaigns.ab_results("k1")
    assert at(mock.last) == ("GET", "/agents/campaigns/k1/ab")
    client.campaigns.promote("k1", "B")
    assert at(mock.last) == ("POST", "/agents/campaigns/k1/ab/promote")
    assert mock.last_json() == {"variant_id": "B"}


def test_async_campaigns_from_json_contacts(make_async_client):
    async def main():
        client, mock, _ = make_async_client(json_response(201, {"id": "k1"}))
        await client.campaigns.create_from_contacts({"name": "API", "agent_id": "a1"}, [{"phone": "+919876543210"}],
                                                    idempotency_key="k")
        assert at(mock.last) == ("POST", "/agents/campaigns/json")
        assert mock.last.headers["idempotency-key"] == "k"
        await client.campaigns.add_contacts("k1", [{"phone": "+919876543211"}], idempotency_key="k2")
        assert at(mock.last) == ("POST", "/agents/campaigns/k1/contacts")

    asyncio.run(main())


# ── live sessions ────────────────────────────────────────────────────────────

MINTED = {
    "ws_url": "wss://api.example.test/api/v1/agents/a1/live",
    "token": "vm_lst_abc",
    "expires_at": "2026-12-03T10:15:42Z",
    "expires_in": 60,
    "subprotocol": "voicemint.live",
}


def test_live_sessions_create(make_client):
    client, mock, _ = make_client(json_response(201, MINTED))
    assert client.live_sessions.create("a1") == MINTED
    assert at(mock.last) == ("POST", "/agents/a1/live-sessions")
    assert mock.last.content == b""

    client.live_sessions.create("a1", {"name": "Asha"})
    assert mock.last_json() == {"variables": {"name": "Asha"}}


def test_live_sessions_unknown_agent(make_client):
    client, _, _ = make_client(json_response(404, {"detail": "Agent not found"}))
    with pytest.raises(NotFoundError):
        client.live_sessions.create("nope")


# ── async ────────────────────────────────────────────────────────────────────


def test_async_phone_surface(make_async_client):
    async def main():
        client, mock, sleeps = make_async_client(
            json_response(201, {"call_id": "c1", "status": "initiating"}),
            json_response(200, {"id": "c1", "status": "ringing"}),
            json_response(200, {"id": "c1", "status": "busy"}),
            json_response(201, MINTED),
            json_response(200, {"items": [], "purchase_enabled": False}),
        )
        placed = await client.calls.create("a1", "+919876543210", variables={"name": "Asha"})
        assert mock.last_json()["variables"] == {"name": "Asha"}
        assert (await client.calls.wait(placed["call_id"], interval=2))["status"] == "busy"
        assert sleeps == [2]
        assert (await client.live_sessions.create("a1"))["token"] == "vm_lst_abc"
        await client.numbers.list()
        await client.telephony.providers()
        assert at(mock.last) == ("GET", "/agents/telephony/providers")
        await client.campaigns.action("k1", "pause")
        assert at(mock.last) == ("POST", "/agents/campaigns/k1/pause")

    asyncio.run(main())
