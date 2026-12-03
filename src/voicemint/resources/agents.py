"""Agents: ``/agents`` (backend/app/api/endpoints/agents/agents.py).

Request bodies follow AgentCreate / AgentUpdate / ChatRequest in
backend/app/services/agents/schemas.py.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..types import Agent, AgentList, ChatResponse, Deleted, ItemList, LlmConfig, ToolConfig, VoiceConfig
from ._base import AsyncResource, SyncResource, fields, seg


def _agent_body(
    name: Optional[str],
    description: Optional[str],
    instructions: Optional[str],
    greeting: Optional[str],
    llm: Optional[LlmConfig],
    voice: Optional[VoiceConfig],
    knowledge_base_ids: Optional[List[str]],
    tools: Optional[List[ToolConfig]],
    status: Optional[str],
    extra: Dict[str, Any],
) -> Dict[str, Any]:
    body = fields(
        name=name,
        description=description,
        instructions=instructions,
        greeting=greeting,
        llm=llm,
        voice=voice,
        knowledge_base_ids=knowledge_base_ids,
        tools=tools,
        status=status,
    )
    body.update(extra)
    return body


def _chat_body(message: str, session_id: Optional[str]) -> Dict[str, Any]:
    return fields(message=message, session_id=session_id)


class Agents(SyncResource):
    def list(self, *, skip: int = 0, limit: int = 50, q: Optional[str] = None) -> AgentList:
        """``GET /agents`` → ``{"items": [Agent], "total": int}`` (limit 1-200)."""
        return self._client.request("GET", "/agents", params={"skip": skip, "limit": limit, "q": q})

    def get(self, agent_id: str) -> Agent:
        """``GET /agents/{agent_id}``."""
        return self._client.request("GET", f"/agents/{seg(agent_id)}")

    def create(
        self,
        name: str,
        *,
        description: Optional[str] = None,
        instructions: Optional[str] = None,
        greeting: Optional[str] = None,
        llm: Optional[LlmConfig] = None,
        voice: Optional[VoiceConfig] = None,
        knowledge_base_ids: Optional[List[str]] = None,
        tools: Optional[List[ToolConfig]] = None,
        status: Optional[str] = None,
        **extra: Any,
    ) -> Agent:
        """``POST /agents``. Only ``name`` is required; the rest default on
        the server (llm gemini, status "draft", ...)."""
        body = _agent_body(name, description, instructions, greeting, llm, voice,
                           knowledge_base_ids, tools, status, extra)
        return self._client.request("POST", "/agents", json=body)

    def update(
        self,
        agent_id: str,
        *,
        name: Optional[str] = None,
        description: Optional[str] = None,
        instructions: Optional[str] = None,
        greeting: Optional[str] = None,
        llm: Optional[LlmConfig] = None,
        voice: Optional[VoiceConfig] = None,
        knowledge_base_ids: Optional[List[str]] = None,
        tools: Optional[List[ToolConfig]] = None,
        status: Optional[str] = None,
        **extra: Any,
    ) -> Agent:
        """``PATCH /agents/{agent_id}`` — only the fields given are changed."""
        body = _agent_body(name, description, instructions, greeting, llm, voice,
                           knowledge_base_ids, tools, status, extra)
        return self._client.request("PATCH", f"/agents/{seg(agent_id)}", json=body)

    def delete(self, agent_id: str) -> Deleted:
        """``DELETE /agents/{agent_id}`` → ``{"deleted": true}``."""
        return self._client.request("DELETE", f"/agents/{seg(agent_id)}")

    def chat(self, agent_id: str, message: str, session_id: Optional[str] = None) -> ChatResponse:
        """``POST /agents/{agent_id}/chat`` → ``{"session_id", "reply", "sources"}``.

        Costs credits per message. Pass the returned ``session_id`` back to
        continue the same conversation.
        """
        return self._client.request(
            "POST", f"/agents/{seg(agent_id)}/chat", json=_chat_body(message, session_id)
        )

    def sessions(self, agent_id: str) -> ItemList:
        """``GET /agents/{agent_id}/sessions`` → ``{"items": [...]}``."""
        return self._client.request("GET", f"/agents/{seg(agent_id)}/sessions")

    def session_messages(self, session_id: str) -> ItemList:
        """``GET /agents/sessions/{session_id}/messages`` → ``{"items": [...]}``."""
        return self._client.request("GET", f"/agents/sessions/{seg(session_id)}/messages")

    def models(self) -> ItemList:
        """``GET /agents/models`` — the LLM catalogue valid for ``llm``."""
        return self._client.request("GET", "/agents/models")


class AsyncAgents(AsyncResource):
    async def models(self) -> ItemList:
        return await self._client.request("GET", "/agents/models")

    async def list(self, *, skip: int = 0, limit: int = 50, q: Optional[str] = None) -> AgentList:
        return await self._client.request("GET", "/agents", params={"skip": skip, "limit": limit, "q": q})

    async def get(self, agent_id: str) -> Agent:
        return await self._client.request("GET", f"/agents/{seg(agent_id)}")

    async def create(
        self,
        name: str,
        *,
        description: Optional[str] = None,
        instructions: Optional[str] = None,
        greeting: Optional[str] = None,
        llm: Optional[LlmConfig] = None,
        voice: Optional[VoiceConfig] = None,
        knowledge_base_ids: Optional[List[str]] = None,
        tools: Optional[List[ToolConfig]] = None,
        status: Optional[str] = None,
        **extra: Any,
    ) -> Agent:
        body = _agent_body(name, description, instructions, greeting, llm, voice,
                           knowledge_base_ids, tools, status, extra)
        return await self._client.request("POST", "/agents", json=body)

    async def update(
        self,
        agent_id: str,
        *,
        name: Optional[str] = None,
        description: Optional[str] = None,
        instructions: Optional[str] = None,
        greeting: Optional[str] = None,
        llm: Optional[LlmConfig] = None,
        voice: Optional[VoiceConfig] = None,
        knowledge_base_ids: Optional[List[str]] = None,
        tools: Optional[List[ToolConfig]] = None,
        status: Optional[str] = None,
        **extra: Any,
    ) -> Agent:
        body = _agent_body(name, description, instructions, greeting, llm, voice,
                           knowledge_base_ids, tools, status, extra)
        return await self._client.request("PATCH", f"/agents/{seg(agent_id)}", json=body)

    async def delete(self, agent_id: str) -> Deleted:
        return await self._client.request("DELETE", f"/agents/{seg(agent_id)}")

    async def chat(self, agent_id: str, message: str, session_id: Optional[str] = None) -> ChatResponse:
        return await self._client.request(
            "POST", f"/agents/{seg(agent_id)}/chat", json=_chat_body(message, session_id)
        )

    async def sessions(self, agent_id: str) -> ItemList:
        return await self._client.request("GET", f"/agents/{seg(agent_id)}/sessions")

    async def session_messages(self, session_id: str) -> ItemList:
        return await self._client.request("GET", f"/agents/sessions/{seg(session_id)}/messages")
