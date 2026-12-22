# Changelog — voicemint (Python)

## 0.3.2

- README: install with `pip install voicemint` from PyPI. The previous README
  said the package was not on PyPI yet. No code changes.

## 0.3.1

- The default base URL is now `https://api.voicemint.io/api/v1`, the
  VoiceMint developer API address. The previous default,
  `https://voicemint-api.alphaaiservice.com/api/v1`, still works: it serves
  the same API, so nothing breaks if you pinned it with `base_url` or
  `VOICEMINT_BASE_URL`.

## 0.3.0

The SDK moved to its own repository (github.com/alphaaiservice/voicemint-python)
and is MIT licensed.

Added, on both `VoiceMint` and `AsyncVoiceMint` — every app in the product,
not only Agents (see API-COVERAGE.md for each endpoint):

- `voices`: `list`, `get`, `clone`, `delete`, `speak`, `catalog` (Voice Lab
  voice cloning and the voice catalogue).
- `translation`: `text`, `audio`, `detect_language`, `languages`,
  `create_audio_job`, `get_job`, `job_result`, `list_jobs`, `delete_job`,
  `wait_job`, `dub`.
- `audio`: `isolate`, `get_job`, `cancel_job`, `wait_job`,
  `download_track`, `isolation_presets`, `effects`, `apply_effects` (voice
  changer), `process`, `convert`, `info`, `formats`.
- `music`: `generate`, `generate_lyria`, `history`, `get_history_entry`,
  `delete_history_entry`; `music.songs`: `create`, `list`, `get`,
  `delete`, `job`, `wait`.
- `video`: `generate`, `models`, `create_extended`, `extended_status`;
  `video.dubbing`: `create_project`, `list_projects`, `get_project`,
  `delete_project`, `upload`, `dub`, `download`.
- `image`: `generate`, `edit` (image tools), `upload`, `models`.
- `jobs`: `get`, `status`, `list`, `cancel`, `retry`, `delete`, `wait`
  (backoff + timeout), `download` (sends the key only to the API host).
- `meet`: `personas`, `categories`; `meet.experts`: `list`, `get`,
  `create`, `update`, `delete`, `start_session`, `sessions`; `meet.meets`:
  `list`, `create`, `get`, `update`, `delete`, `end`, `claims`,
  `add_source`, `remove_source`, `set_questions`, `create_live_session`.
- `voicemint.JobFailedError`; `AudioResponse.headers` (every response
  header); `ISOLATION_PRESETS`, `IMAGE_TOOLS`.
- CI on Python 3.9-3.13 (ruff, pytest, build).

Also in this release: `campaigns.create_from_contacts` (JSON contacts with per-contact
variables / language / timezone), `campaigns.add_contacts` (append), both
with `idempotency_key`; `campaigns.ab_results`, `campaigns.promote`; the
`skip-next` campaign action.

## 0.2.0

Added (backwards compatible), on both `VoiceMint` and `AsyncVoiceMint`:

- `calls.create`, `calls.get`, `calls.list`, `calls.wait` — single outbound
  phone calls (`/agents/calls`). `wait` polls until a terminal status and
  raises `voicemint.WaitTimeoutError`.
- `numbers.list`, `numbers.search`, `numbers.buy`, `numbers.assign`,
  `numbers.release` and `telephony.providers` (`/agents/numbers`,
  `/agents/telephony/providers`).
- `campaigns.create` (CSV + settings), `campaigns.preview`, `campaigns.get`,
  `campaigns.list`, `campaigns.action` (`start` | `pause` | `resume` |
  `cancel`), `campaigns.contacts`, `campaigns.delete`.
- `live_sessions.create(agent_id, variables=None)` — mints the single-use
  live-voice token a browser (or `@voicemint/widget`) needs.
- TypedDicts for calls, numbers, providers, campaigns and live-session tokens.

Server availability: everything above is served by `main` today except the
`variables` argument of `calls.create` and `live_sessions.create`, which
needs the phone release (MR !116 / !118 / !121); older servers ignore it.

Retry rules are unchanged: POSTs (placing a call, buying a number, creating
a campaign, minting a token) are retried only on 429.

## 0.1.0

First release: agents, knowledge bases, text to speech, speech to text,
credits, generic `request`, typed errors and retries.
