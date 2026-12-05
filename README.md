# VoiceMint Python SDK

Official Python client for the VoiceMint public API: agents, knowledge bases,
text to speech, speech to text, credits, phone calls and numbers, campaigns,
live-voice tokens — and any other endpoint through
`client.request(...)`.

- Python 3.9+, one dependency (`httpx`)
- Sync (`VoiceMint`) and asyncio (`AsyncVoiceMint`) clients
- Typed errors, automatic retries on rate limits and transient failures

## Install

The SDK is not on PyPI yet; install it from GitHub:

```bash
pip install "git+https://github.com/alphaaiservice/voicemint-python.git"
# a specific release
pip install "git+https://github.com/alphaaiservice/voicemint-python.git@v0.3.0"
# or from a local checkout
git clone https://github.com/alphaaiservice/voicemint-python.git
pip install ./voicemint-python
```

## Authentication

Create a secret key in the VoiceMint web app: **Settings → Developers → create
an app → New secret key**. It looks like `vm_sk_live_…` (or `vm_sk_test_…`)
and is shown once.

```bash
export VOICEMINT_API_KEY=vm_sk_live_...
```

```python
from voicemint import VoiceMint

client = VoiceMint()                       # reads VOICEMINT_API_KEY
client = VoiceMint(api_key="vm_sk_live_...")
```

Requests run as the key's owner: the same agents, files, history and credits
as in the web app, limited to the products the key was given
(`agents`, `meet`, `media`, read-only or read/write).

> **Keep the key on your server.** A secret key can spend your credits. Never
> put it in a browser page, a mobile app, or a public repository. Call
> VoiceMint from your backend and pass only results to your front end. If a
> key leaks, revoke it under Settings → Developers; it stops working at once.

### Options

| argument | default | |
|---|---|---|
| `api_key` | `$VOICEMINT_API_KEY` | secret key |
| `base_url` | `$VOICEMINT_BASE_URL` or `https://voicemint-api.alphaaiservice.com/api/v1` | dev: `https://voicemint-api.alphaaidev.cloud/api/v1` (`voicemint.DEV_BASE_URL`) |
| `timeout` | `60.0` | seconds (float or `httpx.Timeout`) |
| `max_retries` | `2` | see [Retries](#retries) |
| `default_headers` | — | extra headers on every request |
| `http_client` | — | your own `httpx.Client` / `httpx.AsyncClient` (proxies, mocks) |

Every request sends `Authorization: Bearer <key>` and
`User-Agent: voicemint-python/<version>`.

## Examples

### Chat with an agent

```python
first = client.agents.chat("AGENT_ID", "Hi! What are your opening hours?")
print(first["reply"])            # the agent's answer
print(first["sources"])          # knowledge-base passages it used

# continue the same conversation
nxt = client.agents.chat("AGENT_ID", "And on Sundays?", session_id=first["session_id"])
```

Manage agents:

```python
agent = client.agents.create(
    "Support bot",
    instructions="You answer customer questions briefly.",
    llm={"provider": "openai", "model": "gpt-6.1-terra", "temperature": 0.3},
    knowledge_base_ids=["KB_ID"],
    status="active",
)
client.agents.models()                              # valid llm provider/model ids
client.agents.update(agent["id"], greeting="Hello! How can I help?")
page = client.agents.list(limit=20, q="support")   # {"items": [...], "total": n}
client.agents.sessions(agent["id"])                 # {"items": [...]}
client.agents.session_messages("SESSION_ID")        # {"items": [...]}
client.agents.delete(agent["id"])
```

### Upload a file to a knowledge base

```python
kb = client.knowledge.create("Product docs")
source = client.knowledge.upload_file(kb["id"], "handbook.pdf")   # path, bytes or open file
print(source["status"])  # "processing" — ingestion runs in the background

import time
while client.knowledge.sources(kb["id"])["items"][0]["status"] == "processing":
    time.sleep(2)

client.knowledge.add_text(kb["id"], "FAQ", "Refunds within 30 days.")
client.knowledge.add_url(kb["id"], "https://example.com/pricing")
hits = client.knowledge.search(kb["id"], "refund policy", top_k=3)["items"]
```

Files are limited to 25 MB.

### Text to speech, saved to a file

```python
audio = client.text_to_speech.create(
    "Thanks for calling VoiceMint!",
    voice="alloy",           # OpenAI voice; or provider="gemini", voice="Kore"
    format="mp3",            # mp3 | wav | ogg
    speed=1.0,
)
audio.write_to_file("greeting.mp3")
print(audio.content_type, len(audio.content))
```

`create` returns an `AudioResponse` with `content` (bytes), `content_type`,
and — when `save_to_history=True` — `audio_url` and `history_entry_id`.

### Speech to text

```python
result = client.speech_to_text.transcribe("call.mp3", language="en")
print(result["text"], result["confidence"])
```

### Credits

```python
client.credits.balance()["total_available"]
```

### Phone calls

> Placing calls needs at least one phone number on the account and
> `agents.write`. Options marked † are **available after the phone
> release** (MR !116 / !118 / !121): older servers ignore them.

```python
placed = client.calls.create(
    "AGENT_ID",
    "+919876543210",                      # E.164
    from_number_id="NUMBER_ID",           # optional: default number otherwise
    variables={"name": "Asha", "order_id": "A-77"},   # † fills {name}, {order_id}
)
call = client.calls.wait(placed["call_id"], timeout=600)
print(call["status"], call["duration_sec"], call.get("transcript"))

client.calls.get("CALL_ID")
client.calls.list(agent_id="AGENT_ID", status="ended", date_from="2026-12-01")
```

`calls.wait` polls `GET /agents/calls/{id}` (every 3 s by default) until the
status is `ended`, `failed`, `busy`, `no_answer` or `canceled`, and raises
`voicemint.WaitTimeoutError` (with `.last`) when it runs out of time. Calls
are rate-limited per account (429 → `RateLimitError`, retried automatically).

### Phone numbers

```python
client.telephony.providers()          # {"items": [{"id", "can_search", "can_buy", ...}], "purchase_enabled"}
client.numbers.list()                 # your numbers
client.numbers.search("US", "Local", contains="415", provider="twilio")
num = client.numbers.buy("+14155550100", provider="twilio", agent_id="AGENT_ID")
client.numbers.assign(num["id"], "OTHER_AGENT_ID")   # or None to unassign
client.numbers.release(num["id"])
```

`search` and `buy` answer 403 unless number purchase is enabled for the
platform (`purchase_enabled`). Buying spends real money on the platform's
provider account.

### Campaigns

```python
campaign = client.campaigns.create(
    "contacts.csv",                       # path, bytes, open file or (name, bytes) tuple
    {
        "name": "Renewals",
        "agent_id": "AGENT_ID",
        "concurrency": 3,
        "window": {"timezone": "Asia/Kolkata", "start": "10:00", "end": "18:00", "days": [0, 1, 2, 3, 4]},
        "retry": {"max_attempts": 2, "delay_minutes": 30},
    },
)
client.campaigns.action(campaign["id"], "start")    # start | pause | resume | cancel
client.campaigns.get(campaign["id"])
client.campaigns.list(status="running")
client.campaigns.contacts(campaign["id"], status="failed")
```

`campaigns.preview(file)` validates a CSV without saving it. CSV columns
become `{variables}` in the agent's prompt.

### Live voice tokens (for browsers and the widget)

A browser must never see your secret key. Your server mints a single-use,
60-second live-session token and hands it to the page — this is the token
endpoint the [`@voicemint/widget`](../widget/README.md) calls:

```python
# e.g. FastAPI
@app.post("/voicemint-token")
def voicemint_token(body: dict, user=Depends(current_user)):
    return client.live_sessions.create(body["agent_id"], variables={"name": user.first_name})  # † variables
    # -> {"ws_url", "token", "expires_at", "expires_in", "subprotocol"}
```

Check that the signed-in user may talk to that agent before minting.

### Any other endpoint

Everything in the API reference is reachable with `request`:

```python
client.request("GET", "/text-to-speech/history", params={"limit": 10})
client.request("POST", "/some/endpoint", json={...})
client.request("POST", "/some/upload", files={"file": ("a.wav", data, "audio/wav")}, data={"name": "x"})
```

It returns parsed JSON, `bytes` for binary bodies, `str` for text, `None` for
an empty body, or the `httpx.Response` with `raw=True`.

### Async

```python
import asyncio
from voicemint import AsyncVoiceMint

async def main():
    async with AsyncVoiceMint() as client:
        r = await client.agents.chat("AGENT_ID", "Hello")
        print(r["reply"])

asyncio.run(main())
```

## Errors

Every API error is a `voicemint.APIError` with `status`, `message` (from the
response's `detail`), `body` (the parsed response) and `headers`.

| status | exception |
|---|---|
| 400 | `BadRequestError` |
| 401 | `AuthenticationError` — missing, wrong, revoked or expired key |
| 402 | `InsufficientCreditsError` |
| 403 | `PermissionDeniedError` — route not available to keys, outside the key's permissions, or owner inactive |
| 404 | `NotFoundError` |
| 422 | `ValidationError` — `message` lists the failing fields |
| 429 | `RateLimitError` — `retry_after` seconds |
| 5xx | `InternalServerError` |
| other | `APIError` |
| no response | `APIConnectionError`, `APITimeoutError` |

All inherit from `voicemint.VoiceMintError`.

```python
from voicemint import InsufficientCreditsError, RateLimitError, APIError

try:
    client.agents.chat(agent_id, "Hi")
except InsufficientCreditsError:
    notify_billing()
except RateLimitError as e:
    schedule_retry(after=e.retry_after)
except APIError as e:
    log.error("VoiceMint %s: %s", e.status, e.message)
```

Keys can never reach `/admin`, `/applications`, `/users`, `/auth`, `/debug`,
`/subscriptions`, and can only read `/credits` (403).

## Retries

- **429**: retried for every method, after the server's `Retry-After`
  (capped at 60 s). The limit is checked before the endpoint runs, so a
  retried POST is never applied twice.
- **5xx and connection errors/timeouts**: retried only for idempotent
  methods (`GET`, `HEAD`, `PUT`, `DELETE`) with exponential backoff and
  jitter (0.5 s, 1 s, 2 s … up to 8 s).
- **POST and PATCH are never retried on 5xx or connection errors**: the
  request may already have run (and spent credits).

`max_retries=2` (default) means up to 3 attempts; `max_retries=0` disables
retries.

## Development

```bash
cd sdks/python
pip install -e ".[dev]"
pytest -q
```

See `examples/quickstart.py` for an end-to-end script.

## License

MIT, see [LICENSE](LICENSE). Security issues: see [SECURITY.md](SECURITY.md).
