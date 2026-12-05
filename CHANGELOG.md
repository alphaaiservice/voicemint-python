# Changelog — voicemint (Python)

## Unreleased

Added: `campaigns.create_from_contacts` (JSON contacts with per-contact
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
