from .._ops import async_resource, sync_resource
from ._polling import JobFailedError
from .agents import Agents, AsyncAgents
from .audio import ISOLATION_PRESETS, _AudioOps
from .calls import AsyncCalls, Calls, WaitTimeoutError
from .campaigns import AsyncCampaigns, Campaigns
from .credits import AsyncCredits, Credits
from .knowledge import AsyncKnowledge, Knowledge
from .live_sessions import AsyncLiveSessions, LiveSessions
from .media import IMAGE_TOOLS, _ImageOps, _JobsOps, _VideoOps
from .meet import _MeetOps
from .music import _MusicOps
from .numbers import AsyncNumbers, AsyncTelephony, Numbers, Telephony
from .speech import AsyncSpeechToText, AsyncTextToSpeech, AudioResponse, SpeechToText, TextToSpeech
from .translation import _TranslationOps
from .voices import _VoicesOps

Voices = sync_resource(_VoicesOps)
AsyncVoices = async_resource(_VoicesOps)
Translation = sync_resource(_TranslationOps)
AsyncTranslation = async_resource(_TranslationOps)
Audio = sync_resource(_AudioOps)
AsyncAudio = async_resource(_AudioOps)
Music = sync_resource(_MusicOps)
AsyncMusic = async_resource(_MusicOps)
Video = sync_resource(_VideoOps)
AsyncVideo = async_resource(_VideoOps)
Image = sync_resource(_ImageOps)
AsyncImage = async_resource(_ImageOps)
Jobs = sync_resource(_JobsOps)
AsyncJobs = async_resource(_JobsOps)
Meet = sync_resource(_MeetOps)
AsyncMeet = async_resource(_MeetOps)

__all__ = [
    "Agents",
    "AsyncAgents",
    "Calls",
    "AsyncCalls",
    "WaitTimeoutError",
    "Campaigns",
    "AsyncCampaigns",
    "Credits",
    "AsyncCredits",
    "Knowledge",
    "AsyncKnowledge",
    "LiveSessions",
    "AsyncLiveSessions",
    "Numbers",
    "AsyncNumbers",
    "Telephony",
    "AsyncTelephony",
    "TextToSpeech",
    "AsyncTextToSpeech",
    "SpeechToText",
    "AsyncSpeechToText",
    "AudioResponse",
    "Voices",
    "AsyncVoices",
    "Translation",
    "AsyncTranslation",
    "Audio",
    "AsyncAudio",
    "Music",
    "AsyncMusic",
    "Video",
    "AsyncVideo",
    "Image",
    "AsyncImage",
    "Jobs",
    "AsyncJobs",
    "Meet",
    "AsyncMeet",
    "JobFailedError",
    "ISOLATION_PRESETS",
    "IMAGE_TOOLS",
]
