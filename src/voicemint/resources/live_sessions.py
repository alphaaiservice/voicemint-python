"""Live-session tokens: ``POST /agents/{agent_id}/live-sessions``
(backend/app/api/endpoints/agents/live.py ``create_live_session``, minted by
backend/app/core/api_key_ws.py ``mint_for_request``).

Your server calls this with its secret key and hands the result to a browser
or mobile app (for example the ``@voicemint/widget``'s token endpoint), which
opens ``ws_url`` with the single-use, 60-second token. The secret key never
leaves your server.
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

from ..types import LiveSessionToken
from ._base import AsyncResource, SyncResource, seg


def _body(variables: Optional[Mapping[str, Any]]) -> Optional[Dict[str, Any]]:
    return {"variables": dict(variables)} if variables else None


class LiveSessions(SyncResource):
    def create(self, agent_id: str, variables: Optional[Mapping[str, Any]] = None) -> LiveSessionToken:
        """``POST /agents/{agent_id}/live-sessions`` (201) → ``{"ws_url",
        "token", "expires_at", "expires_in", "subprotocol"}``. Needs
        ``agents.write``. ``variables`` fill ``{name}`` placeholders in the
        agent's prompt for this session — available after the phone release
        (MR !116 / !118 / !121); older servers ignore them."""
        return self._client.request("POST", f"/agents/{seg(agent_id)}/live-sessions", json=_body(variables))


class AsyncLiveSessions(AsyncResource):
    async def create(self, agent_id: str, variables: Optional[Mapping[str, Any]] = None) -> LiveSessionToken:
        return await self._client.request("POST", f"/agents/{seg(agent_id)}/live-sessions", json=_body(variables))
