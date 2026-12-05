"""Phone numbers and telephony providers: ``/agents/numbers``,
``/agents/telephony/providers`` (backend/app/api/endpoints/agents/calls.py).

Listing reads your numbers directly; search, buy, assign and release are
proxied to voice-runtime, which owns the provider side. Search and buy answer
403 unless number purchase is enabled (``purchase_enabled``), 409 when the
provider cannot do it through its API, 422 for an unknown or unconfigured
provider, 503 before phone numbers are set up.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from ..types import AvailableNumbers, NumberList, PhoneNumber, ProviderList, ReleasedNumber
from ._base import AsyncResource, SyncResource, fields, seg


def _search_params(
    country: str, kind: str, contains: Optional[str], provider: Optional[str], area_code: Optional[str]
) -> Dict[str, Any]:
    return fields(country=country, kind=kind, contains=contains, area_code=area_code, provider=provider)


def _buy_body(
    number: str, provider: Optional[str], agent_id: Optional[str], friendly_name: Optional[str]
) -> Dict[str, Any]:
    return fields(number=number, provider=provider, agent_id=agent_id, friendly_name=friendly_name)


class Numbers(SyncResource):
    def list(self) -> NumberList:
        """``GET /agents/numbers`` → ``{"items", "purchase_enabled"}`` — calls.py ``list_numbers``."""
        return self._client.request("GET", "/agents/numbers")

    def search(
        self,
        country: str = "US",
        kind: str = "Local",
        contains: Optional[str] = None,
        provider: Optional[str] = None,
        *,
        area_code: Optional[str] = None,
    ) -> AvailableNumbers:
        """``GET /agents/numbers/available`` — calls.py ``available_numbers``.
        ``kind``: ``Local`` | ``TollFree`` | ``Mobile``; ``provider``: an id from
        :meth:`Telephony.providers` with ``can_search``."""
        return self._client.request(
            "GET", "/agents/numbers/available", params=_search_params(country, kind, contains, provider, area_code)
        )

    def buy(
        self,
        number: str,
        provider: Optional[str] = None,
        agent_id: Optional[str] = None,
        *,
        friendly_name: Optional[str] = None,
    ) -> PhoneNumber:
        """``POST /agents/numbers`` (201) — calls.py ``buy_number``. Spends real
        money on the platform's provider account; never retried on 5xx."""
        return self._client.request(
            "POST", "/agents/numbers", json=_buy_body(number, provider, agent_id, friendly_name)
        )

    def assign(self, number_id: str, agent_id: Optional[str]) -> PhoneNumber:
        """``PATCH /agents/numbers/{number_id}`` ``{"agent_id"}`` — calls.py
        ``assign_number``. ``None`` unassigns the number."""
        return self._client.request("PATCH", f"/agents/numbers/{seg(number_id)}", json={"agent_id": agent_id})

    def release(self, number_id: str) -> ReleasedNumber:
        """``DELETE /agents/numbers/{number_id}`` — calls.py ``release_number``.
        Routing stops at once; ``released_at_provider`` says whether the
        provider released it too."""
        return self._client.request("DELETE", f"/agents/numbers/{seg(number_id)}")


class AsyncNumbers(AsyncResource):
    async def list(self) -> NumberList:
        return await self._client.request("GET", "/agents/numbers")

    async def search(
        self,
        country: str = "US",
        kind: str = "Local",
        contains: Optional[str] = None,
        provider: Optional[str] = None,
        *,
        area_code: Optional[str] = None,
    ) -> AvailableNumbers:
        return await self._client.request(
            "GET", "/agents/numbers/available", params=_search_params(country, kind, contains, provider, area_code)
        )

    async def buy(
        self,
        number: str,
        provider: Optional[str] = None,
        agent_id: Optional[str] = None,
        *,
        friendly_name: Optional[str] = None,
    ) -> PhoneNumber:
        return await self._client.request(
            "POST", "/agents/numbers", json=_buy_body(number, provider, agent_id, friendly_name)
        )

    async def assign(self, number_id: str, agent_id: Optional[str]) -> PhoneNumber:
        return await self._client.request("PATCH", f"/agents/numbers/{seg(number_id)}", json={"agent_id": agent_id})

    async def release(self, number_id: str) -> ReleasedNumber:
        return await self._client.request("DELETE", f"/agents/numbers/{seg(number_id)}")


class Telephony(SyncResource):
    def providers(self) -> ProviderList:
        """``GET /agents/telephony/providers`` → ``{"items", "purchase_enabled"}``
        — calls.py ``list_providers``. Each item says what the provider can do
        (``can_search``, ``can_buy``, ``can_release``, ``can_call``, ``note``)."""
        return self._client.request("GET", "/agents/telephony/providers")


class AsyncTelephony(AsyncResource):
    async def providers(self) -> ProviderList:
        return await self._client.request("GET", "/agents/telephony/providers")
