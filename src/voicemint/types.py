"""Response shapes, mirroring the backend's pydantic models.

Responses are returned as plain ``dict``s; these TypedDicts only describe
them for editors and type checkers. Sources (on the backend):

- Agent, LlmConfig, VoiceConfig, ToolConfig, ChatResponse, KbHit (chat):
  ``backend/app/services/agents/schemas.py``
- KnowledgeBase, KbSource, KbHit (search):
  ``backend/app/services/agents/knowledge/schemas.py``
- CreditBalance: ``backend/app/schemas/credits.py`` (CreditBalanceResponse)
- Transcription: ``backend/app/schemas/speech_to_text.py`` (TranscriptionResult)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class LlmConfig(TypedDict, total=False):
    provider: str  # "gemini" | "openai" | "anthropic" | "groq"
    model: str
    temperature: float


class VoiceConfig(TypedDict, total=False):
    character_id: Optional[str]
    provider: str  # "gemini" | "openai"
    voice_name: str
    language: str


class ToolConfig(TypedDict, total=False):
    type: str
    name: str
    config: Dict[str, Any]


class Agent(TypedDict, total=False):
    id: str
    name: str
    description: str
    instructions: str
    greeting: str
    llm: LlmConfig
    voice: VoiceConfig
    knowledge_base_ids: List[str]
    tools: List[ToolConfig]
    status: str  # "draft" | "active"
    owner_id: str
    org_id: Optional[str]
    created_at: str
    updated_at: str


class AgentList(TypedDict):
    items: List[Agent]
    total: int


class ChatSource(TypedDict, total=False):
    text: str
    score: float
    source_id: Optional[str]
    source_title: Optional[str]
    kb_id: Optional[str]


class ChatResponse(TypedDict):
    session_id: str
    reply: str
    sources: List[ChatSource]


class ItemList(TypedDict):
    items: List[Dict[str, Any]]


class Deleted(TypedDict):
    deleted: bool


class KnowledgeBase(TypedDict, total=False):
    id: str
    name: str
    description: str
    source_count: int
    chunk_count: int
    owner_id: str
    org_id: Optional[str]
    created_at: str
    updated_at: str


class KnowledgeBaseList(TypedDict):
    items: List[KnowledgeBase]


class KbSource(TypedDict, total=False):
    id: str
    kb_id: str
    kind: str  # "file" | "url" | "text"
    title: str
    status: str  # "processing" | "ready" | "failed"
    error: Optional[str]
    chunk_count: int
    created_at: str


class KbSourceList(TypedDict):
    items: List[KbSource]


class KbHit(TypedDict):
    text: str
    score: float
    source_id: str
    source_title: str
    kb_id: str


class KbHitList(TypedDict):
    items: List[KbHit]


class CreditBalance(TypedDict, total=False):
    quota: int
    allocated: int
    remaining: int
    used_this_period: int
    bonus: int
    total_available: int
    lifetime_used: int
    billing_period_start: Optional[str]
    billing_period_end: Optional[str]
    subscription_tier: Optional[str]


class Transcription(TypedDict, total=False):
    text: str
    language: str
    confidence: float
    processing_time: float
    audio_metadata: Dict[str, Any]
    segments: Optional[List[Dict[str, Any]]]
    word_timestamps: Optional[List[Dict[str, Any]]]
    word_count: Optional[int]
    speaker_count: Optional[int]
    quality_score: Optional[float]
    provider: Optional[str]
    history_id: Optional[str]
