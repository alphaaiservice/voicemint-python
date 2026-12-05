"""Response shapes, mirroring the backend's pydantic models.

Responses are returned as plain ``dict``s; these TypedDicts only describe
them for editors and type checkers. Sources (on the backend):

- Agent, LlmConfig, VoiceConfig, ToolConfig, ChatResponse, KbHit (chat):
  ``backend/app/services/agents/schemas.py``
- KnowledgeBase, KbSource, KbHit (search):
  ``backend/app/services/agents/knowledge/schemas.py``
- CreditBalance: ``backend/app/schemas/credits.py`` (CreditBalanceResponse)
- Transcription: ``backend/app/schemas/speech_to_text.py`` (TranscriptionResult)
- CallCreated: ``backend/app/services/agents/outbound_calls.py`` (place_call)
- Call, CallSummary, PhoneNumber: ``backend/app/services/agents/call_logs.py``
  (call_summary, get_call, number_view); statuses in
  ``backend/app/api/endpoints/agents/calls.py`` (CallStatus)
- Campaign settings: ``backend/app/services/agents/campaigns.py`` (CampaignSettings)
- LiveSessionToken: ``backend/app/core/api_key_ws.py`` (mint_for_request)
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


# ── phone calls, numbers, campaigns, live sessions (0.2.0) ──────────────────


class CallCreated(TypedDict, total=False):
    call_id: str
    status: str
    agent_id: str
    to_number: str
    from_number: str
    credits_reserved: int


class CallSummary(TypedDict, total=False):
    id: str
    direction: Optional[str]  # "inbound" | "outbound"
    status: str  # initiating | ringing | in_progress | transferring | ended | failed | busy | no_answer | canceled
    agent_id: Optional[str]
    agent_name: Optional[str]
    from_number: Optional[str]
    to_number: Optional[str]
    purpose: Optional[str]
    campaign_id: Optional[str]
    contact_name: Optional[str]
    started_at: Optional[str]
    answered_at: Optional[str]
    ended_at: Optional[str]
    duration_sec: float
    billable_minutes: int
    end_reason: Optional[str]
    has_recording: bool


class Call(CallSummary, total=False):
    transcript: List[Dict[str, Any]]  # {speaker, text, at_seconds}
    dispositions: List[Dict[str, Any]]  # {name, values, error, created_at}
    recording: Optional[Dict[str, Any]]
    metadata: Dict[str, Any]


class CallList(TypedDict):
    items: List[CallSummary]
    total: int


class PhoneNumber(TypedDict, total=False):
    id: str
    number: str
    friendly_name: Optional[str]
    provider: Optional[str]
    status: str
    agent_id: Optional[str]
    agent_name: Optional[str]
    after_hours_agent_id: Optional[str]
    timezone: Optional[str]
    created_at: Optional[str]


class NumberList(TypedDict):
    items: List[PhoneNumber]
    purchase_enabled: bool


class AvailableNumbers(TypedDict, total=False):
    items: List[Dict[str, Any]]


class ReleasedNumber(TypedDict, total=False):
    released_at_provider: bool


class TelephonyProvider(TypedDict, total=False):
    id: str
    can_search: bool
    can_buy: bool
    can_release: bool
    can_call: bool
    note: Optional[str]


class ProviderList(TypedDict):
    items: List[TelephonyProvider]
    purchase_enabled: bool


class Campaign(TypedDict, total=False):
    id: str
    name: str
    agent_id: str
    status: str  # draft | scheduled | running | paused | completed | cancelled


class CampaignList(TypedDict):
    items: List[Campaign]
    total: int


class CampaignPreview(TypedDict, total=False):
    valid: int
    sample: List[Dict[str, Any]]
    max_contacts: int
    estimated_credits: int
    credits_per_minute: int


class LiveSessionToken(TypedDict):
    ws_url: str
    token: str  # vm_lst_..., single use, 60 s
    expires_at: str
    expires_in: int
    subprotocol: str  # "voicemint.live"


# ── Voice Lab, Music, Video, Image (0.3.0) ──────────────────────────────────


class ClonedVoice(TypedDict, total=False):
    id: str
    name: str
    description: Optional[str]
    type: str  # "instant" | "basic" | "advanced" | "professional" | "realtime"
    status: str  # "pending" | "processing" | "training" | "completed" | "failed" | "cancelled"
    quality: str
    creator_id: str
    created_at: str
    updated_at: str
    training_progress: float
    audio_samples: List[Dict[str, Any]]
    voice_characteristics: Dict[str, Any]


class VoiceCatalog(TypedDict, total=False):
    categories: Dict[str, Any]
    total_voices: int
    providers_available: List[str]


class TranslationJob(TypedDict, total=False):
    job_id: str
    status: str  # "pending" | "processing" | "completed" | "failed"
    progress: int
    current_step: Optional[str]
    source_text: Optional[str]
    translated_text: Optional[str]
    translated_audio_url: Optional[str]
    error: Optional[str]
    created_at: str
    updated_at: str
    completed_at: Optional[str]


class MusicTrack(TypedDict, total=False):
    track_id: str
    audio_url: str
    preview_url: str
    style: str
    duration_seconds: float
    metadata: Dict[str, Any]
    generation_time_ms: int
    credits_used: int
    created_at: str


class Song(TypedDict, total=False):
    id: int
    title: str
    prompt: str
    lyrics: Optional[str]
    language: str
    genre: str
    mood: Optional[str]
    status: str  # "generating_music" | "completed" | "failed" ...
    audio_url: Optional[str]
    cover_url: Optional[str]
    duration: Optional[float]
    music_job_id: Optional[str]
    created_at: str


class GenerationCreated(TypedDict, total=False):
    generation_id: str
    status: str
    message: str
    estimated_time: Optional[int]
    credits_estimated: int


class GenerationStatus(TypedDict, total=False):
    generation_id: str
    status: str  # "pending" | "processing" | "completed" | "failed" | "cancelled"
    progress: int
    output_url: Optional[str]
    thumbnail_url: Optional[str]
    error_message: Optional[str]
    processing_time_seconds: Optional[float]
    metadata: Dict[str, Any]
