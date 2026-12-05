"""Batch call campaigns: ``/agents/campaigns``
(backend/app/api/endpoints/agents/campaigns.py; the settings schema is
``CampaignSettings`` in backend/app/services/agents/campaigns.py).

A campaign is created as ``draft`` from a CSV of contacts plus settings (or
from JSON contacts: ``create_from_contacts``) and dials only after
``action(id, "start")``. CSV headers / contact ``variables`` become
``{variables}`` for the agent's prompt (lower-case letters, digits and ``_``).
``add_contacts`` appends to a campaign that is still open. Pass an
``idempotency_key`` to make a create / append safe to retry.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Mapping, Optional, Sequence

from .._files import FileInput, to_file_part
from ..types import Campaign, CampaignList, CampaignPreview, Deleted
from ._base import AsyncResource, SyncResource, fields, seg

ACTIONS = frozenset({"start", "pause", "resume", "cancel", "skip-next"})


def _contacts_body(contacts: Sequence[Mapping[str, Any]], default_country: Optional[str]) -> Dict[str, Any]:
    body: Dict[str, Any] = {"contacts": [dict(c) for c in contacts]}
    if default_country:
        body["default_country"] = default_country
    return body


def _key(idempotency_key: Optional[str]) -> Optional[Dict[str, str]]:
    return {"Idempotency-Key": idempotency_key} if idempotency_key else None


def _csv(file: FileInput, filename: Optional[str]) -> Dict[str, Any]:
    name, content, ctype = to_file_part(file, filename, None, default_name="contacts.csv")
    if ctype == "application/octet-stream":
        ctype = "text/csv"
    return {"file": (name, content, ctype)}


def _settings(settings: Mapping[str, Any]) -> Dict[str, str]:
    return {"settings": json.dumps({k: v for k, v in settings.items() if v is not None}, default=str)}


def _action_path(campaign_id: str, action: str) -> str:
    if action not in ACTIONS:
        raise ValueError(f"Unknown campaign action {action!r}: use one of {sorted(ACTIONS)}")
    return f"/agents/campaigns/{seg(campaign_id)}/{action}"


def _page(**params: Any) -> Dict[str, Any]:
    params.setdefault("skip", 0)
    params.setdefault("limit", 50)
    return fields(**params)


class Campaigns(SyncResource):
    def create(
        self, file: FileInput, settings: Mapping[str, Any], *, filename: Optional[str] = None
    ) -> Campaign:
        """``POST /agents/campaigns`` (201), multipart ``file`` (the CSV) +
        ``settings`` (JSON) — campaigns.py ``create_campaign``. ``settings``:
        ``name``, ``agent_id`` (required), ``from_number``, ``purpose``,
        ``start_at``, ``window`` ``{timezone, start, end, days}``,
        ``concurrency``, ``retry`` ``{max_attempts, delay_minutes, on}``."""
        return self._client.request(
            "POST", "/agents/campaigns", files=_csv(file, filename), data=_settings(settings)
        )

    def create_from_contacts(
        self,
        settings: Mapping[str, Any],
        contacts: Sequence[Mapping[str, Any]],
        *,
        default_country: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Campaign:
        """``POST /agents/campaigns/json`` (201) — a draft campaign from JSON
        contacts ``{phone, name?, variables?, language?, timezone?}``; same
        limits and compliance scrub as a CSV. The answer has ``import``
        (``invalid``, ``invalid_count``, ``duplicates``)."""
        body = {**{k: v for k, v in settings.items() if v is not None}, **_contacts_body(contacts, default_country)}
        return self._client.request("POST", "/agents/campaigns/json", json=body, headers=_key(idempotency_key))

    def add_contacts(
        self,
        campaign_id: str,
        contacts: Sequence[Mapping[str, Any]],
        *,
        default_country: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """``POST /agents/campaigns/{campaign_id}/contacts`` — append to a draft,
        scheduled, running or paused campaign → ``{added, duplicates, invalid,
        invalid_count, scrubbed}``."""
        return self._client.request(
            "POST", f"/agents/campaigns/{seg(campaign_id)}/contacts",
            json=_contacts_body(contacts, default_country), headers=_key(idempotency_key),
        )

    def ab_results(self, campaign_id: str) -> Dict[str, Any]:
        """``GET /agents/campaigns/{campaign_id}/ab`` — A/B results per variant."""
        return self._client.request("GET", f"/agents/campaigns/{seg(campaign_id)}/ab")

    def promote(self, campaign_id: str, variant_id: str) -> Campaign:
        """``POST /agents/campaigns/{campaign_id}/ab/promote`` — remaining contacts use ``variant_id``."""
        return self._client.request(
            "POST", f"/agents/campaigns/{seg(campaign_id)}/ab/promote", json={"variant_id": variant_id}
        )

    def preview(self, file: FileInput, *, filename: Optional[str] = None) -> CampaignPreview:
        """``POST /agents/campaigns/preview`` — validate a CSV without saving
        it (campaigns.py ``preview_csv``)."""
        return self._client.request("POST", "/agents/campaigns/preview", files=_csv(file, filename))

    def get(self, campaign_id: str) -> Campaign:
        """``GET /agents/campaigns/{campaign_id}`` — campaigns.py ``get_campaign``."""
        return self._client.request("GET", f"/agents/campaigns/{seg(campaign_id)}")

    def list(
        self, *, status: Optional[str] = None, agent_id: Optional[str] = None, skip: int = 0, limit: int = 50
    ) -> CampaignList:
        """``GET /agents/campaigns`` → ``{"items", "total"}`` — campaigns.py ``list_campaigns``."""
        return self._client.request(
            "GET", "/agents/campaigns", params=_page(status=status, agent_id=agent_id, skip=skip, limit=limit)
        )

    def action(self, campaign_id: str, action: str) -> Campaign:
        """``POST /agents/campaigns/{campaign_id}/{action}`` — campaigns.py
        ``control_campaign``: ``start`` (from draft), ``pause``, ``resume``,
        ``cancel``; 409 when the campaign's status does not allow it."""
        return self._client.request("POST", _action_path(campaign_id, action))

    def contacts(
        self, campaign_id: str, *, status: Optional[str] = None, skip: int = 0, limit: int = 50
    ) -> Dict[str, Any]:
        """``GET /agents/campaigns/{campaign_id}/contacts`` → ``{"items", "total"}``."""
        return self._client.request(
            "GET", f"/agents/campaigns/{seg(campaign_id)}/contacts", params=_page(status=status, skip=skip, limit=limit)
        )

    def delete(self, campaign_id: str) -> Deleted:
        """``DELETE /agents/campaigns/{campaign_id}`` (409 while it can still dial)."""
        return self._client.request("DELETE", f"/agents/campaigns/{seg(campaign_id)}")


class AsyncCampaigns(AsyncResource):
    async def create(
        self, file: FileInput, settings: Mapping[str, Any], *, filename: Optional[str] = None
    ) -> Campaign:
        return await self._client.request(
            "POST", "/agents/campaigns", files=_csv(file, filename), data=_settings(settings)
        )

    async def create_from_contacts(
        self,
        settings: Mapping[str, Any],
        contacts: Sequence[Mapping[str, Any]],
        *,
        default_country: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Campaign:
        body = {**{k: v for k, v in settings.items() if v is not None}, **_contacts_body(contacts, default_country)}
        return await self._client.request("POST", "/agents/campaigns/json", json=body, headers=_key(idempotency_key))

    async def add_contacts(
        self,
        campaign_id: str,
        contacts: Sequence[Mapping[str, Any]],
        *,
        default_country: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        return await self._client.request(
            "POST", f"/agents/campaigns/{seg(campaign_id)}/contacts",
            json=_contacts_body(contacts, default_country), headers=_key(idempotency_key),
        )

    async def ab_results(self, campaign_id: str) -> Dict[str, Any]:
        return await self._client.request("GET", f"/agents/campaigns/{seg(campaign_id)}/ab")

    async def promote(self, campaign_id: str, variant_id: str) -> Campaign:
        return await self._client.request(
            "POST", f"/agents/campaigns/{seg(campaign_id)}/ab/promote", json={"variant_id": variant_id}
        )

    async def preview(self, file: FileInput, *, filename: Optional[str] = None) -> CampaignPreview:
        return await self._client.request("POST", "/agents/campaigns/preview", files=_csv(file, filename))

    async def get(self, campaign_id: str) -> Campaign:
        return await self._client.request("GET", f"/agents/campaigns/{seg(campaign_id)}")

    async def list(
        self, *, status: Optional[str] = None, agent_id: Optional[str] = None, skip: int = 0, limit: int = 50
    ) -> CampaignList:
        return await self._client.request(
            "GET", "/agents/campaigns", params=_page(status=status, agent_id=agent_id, skip=skip, limit=limit)
        )

    async def action(self, campaign_id: str, action: str) -> Campaign:
        return await self._client.request("POST", _action_path(campaign_id, action))

    async def contacts(
        self, campaign_id: str, *, status: Optional[str] = None, skip: int = 0, limit: int = 50
    ) -> Dict[str, Any]:
        return await self._client.request(
            "GET", f"/agents/campaigns/{seg(campaign_id)}/contacts", params=_page(status=status, skip=skip, limit=limit)
        )

    async def delete(self, campaign_id: str) -> Deleted:
        return await self._client.request("DELETE", f"/agents/campaigns/{seg(campaign_id)}")
