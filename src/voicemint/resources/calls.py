"""Phone calls: ``/agents/calls`` (backend/app/api/endpoints/agents/calls.py).

``create`` places one outbound call through voice-runtime
(backend/app/services/agents/outbound_calls.py ``place_call``): owner and
number checks, a per-owner rate limit (429) and a credit reservation. Call
records are written by voice-runtime as the call progresses; read them with
``get`` / ``list``, or ``wait`` for the outcome.
"""

from __future__ import annotations

import time
from typing import Any, Dict, Mapping, Optional

from .._errors import NotFoundError, VoiceMintError
from ..types import Call, CallCreated, CallList
from ._base import AsyncResource, SyncResource, fields, seg

#: Statuses after which a call record no longer changes (calls.py ``CallStatus``).
TERMINAL_CALL_STATUSES = frozenset({"ended", "failed", "busy", "no_answer", "canceled"})

DEFAULT_WAIT_TIMEOUT = 600.0
DEFAULT_WAIT_INTERVAL = 3.0


class WaitTimeoutError(VoiceMintError):
    """``calls.wait`` gave up before the call reached a terminal status.
    ``last`` is the last record read (or ``None``)."""

    def __init__(self, message: str, last: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.last = last


def _create_body(
    agent_id: str,
    to: str,
    from_number_id: Optional[str],
    variables: Optional[Mapping[str, Any]],
    purpose: Optional[str],
) -> Dict[str, Any]:
    return fields(
        agent_id=agent_id,
        to=to,
        from_number_id=from_number_id or None,
        purpose=purpose,
        variables=dict(variables) if variables else None,
    )


def _list_params(**filters: Any) -> Dict[str, Any]:
    filters.setdefault("skip", 0)
    filters.setdefault("limit", 50)
    for key in ("date_from", "date_to"):
        value = filters.get(key)
        if value is not None and hasattr(value, "isoformat"):
            filters[key] = value.isoformat()
    return fields(**filters)


class _Waiter:
    """Shared polling arithmetic: counts the time slept (so a test's fake
    sleep still ends the loop) and the wall clock."""

    def __init__(self, call_id: str, timeout: float, interval: float) -> None:
        self.call_id = call_id
        self.timeout = float(timeout)
        self.interval = max(0.0, float(interval))
        self.deadline = time.monotonic() + self.timeout
        self.waited = 0.0
        self.last: Optional[Dict[str, Any]] = None

    def done(self, record: Optional[Dict[str, Any]]) -> bool:
        if record is not None:
            self.last = record
        return bool(record) and str(record.get("status")) in TERMINAL_CALL_STATUSES

    def next_delay(self) -> float:
        if self.waited + self.interval > self.timeout or time.monotonic() + self.interval > self.deadline:
            status = (self.last or {}).get("status", "unknown")
            raise WaitTimeoutError(
                f"Call {self.call_id} did not finish within {self.timeout:g} s (last status: {status})",
                self.last,
            )
        self.waited += self.interval
        return self.interval


class Calls(SyncResource):
    def create(
        self,
        agent_id: str,
        to: str,
        from_number_id: Optional[str] = None,
        variables: Optional[Mapping[str, Any]] = None,
        *,
        purpose: Optional[str] = None,
    ) -> CallCreated:
        """``POST /agents/calls`` (201) → ``{"call_id", "status", "agent_id",
        "to_number", "from_number", "credits_reserved"}`` — calls.py
        ``place_call``. ``to`` is E.164 (``+919876543210``); ``from_number_id``
        is one of your numbers (default: your default number). ``variables``
        fill ``{name}`` placeholders in the agent's prompt (at most 30) —
        available after the phone release (MR !116 / !118). Never retried on
        5xx: the call may already be ringing."""
        return self._client.request(
            "POST", "/agents/calls", json=_create_body(agent_id, to, from_number_id, variables, purpose)
        )

    def get(self, call_id: str) -> Call:
        """``GET /agents/calls/{call_id}`` — calls.py ``get_call``: the summary
        plus ``transcript``, ``dispositions`` and ``recording``."""
        return self._client.request("GET", f"/agents/calls/{seg(call_id)}")

    def list(self, **filters: Any) -> CallList:
        """``GET /agents/calls`` → ``{"items", "total"}``, newest first —
        calls.py ``list_calls``. Filters: ``agent_id``, ``direction``,
        ``status``, ``campaign_id``, ``date_from`` / ``date_to`` (inclusive IST
        dates, ``date`` or ``"YYYY-MM-DD"``), ``skip``, ``limit`` (1-200)."""
        return self._client.request("GET", "/agents/calls", params=_list_params(**filters))

    def wait(
        self, call_id: str, timeout: float = DEFAULT_WAIT_TIMEOUT, *, interval: float = DEFAULT_WAIT_INTERVAL
    ) -> Call:
        """Poll :meth:`get` until the call is ``ended``, ``failed``, ``busy``,
        ``no_answer`` or ``canceled`` and return that record. Raises
        :class:`WaitTimeoutError` after ``timeout`` seconds. A 404 right after
        ``create`` (not logged yet) is polled again."""
        waiter = _Waiter(call_id, timeout, interval)
        while True:
            try:
                if waiter.done(self.get(call_id)):
                    return waiter.last  # type: ignore[return-value]
            except NotFoundError:
                pass
            self._client._sleep(waiter.next_delay())


class AsyncCalls(AsyncResource):
    async def create(
        self,
        agent_id: str,
        to: str,
        from_number_id: Optional[str] = None,
        variables: Optional[Mapping[str, Any]] = None,
        *,
        purpose: Optional[str] = None,
    ) -> CallCreated:
        return await self._client.request(
            "POST", "/agents/calls", json=_create_body(agent_id, to, from_number_id, variables, purpose)
        )

    async def get(self, call_id: str) -> Call:
        return await self._client.request("GET", f"/agents/calls/{seg(call_id)}")

    async def list(self, **filters: Any) -> CallList:
        return await self._client.request("GET", "/agents/calls", params=_list_params(**filters))

    async def wait(
        self, call_id: str, timeout: float = DEFAULT_WAIT_TIMEOUT, *, interval: float = DEFAULT_WAIT_INTERVAL
    ) -> Call:
        waiter = _Waiter(call_id, timeout, interval)
        while True:
            try:
                if waiter.done(await self.get(call_id)):
                    return waiter.last  # type: ignore[return-value]
            except NotFoundError:
                pass
            await self._client._sleep(waiter.next_delay())
