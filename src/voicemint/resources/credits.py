"""Credits: ``GET /credits/balance`` (backend/app/api/endpoints/credits.py,
``get_credit_balance``; shape CreditBalanceResponse in backend/app/schemas/credits.py).

A key can only read ``/credits``; purchases are refused with 403.
"""

from __future__ import annotations

from ..types import CreditBalance
from ._base import AsyncResource, SyncResource


class Credits(SyncResource):
    def balance(self) -> CreditBalance:
        """Credits left on the key owner's account (``total_available``)."""
        return self._client.request("GET", "/credits/balance")


class AsyncCredits(AsyncResource):
    async def balance(self) -> CreditBalance:
        return await self._client.request("GET", "/credits/balance")
