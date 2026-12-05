"""VoiceMint Python SDK quickstart.

Run on your server (never in a browser or mobile app):

    export VOICEMINT_API_KEY=vm_sk_test_...
    # optional, to use the dev environment:
    # export VOICEMINT_BASE_URL=https://api.example.test/api/v1  # optional override
    python examples/quickstart.py path/to/handbook.pdf

Each step costs credits as in the web app (agent chat, TTS).
"""

from __future__ import annotations

import sys
import time

from voicemint import (
    APIError,
    InsufficientCreditsError,
    PermissionDeniedError,
    RateLimitError,
    VoiceMint,
)


def main() -> None:
    client = VoiceMint()

    balance = client.credits.balance()
    print(f"Credits available: {balance.get('total_available')}")

    # 1. A knowledge base with one uploaded file.
    kb = client.knowledge.create("Quickstart docs", description="Created by the SDK example")
    if len(sys.argv) > 1:
        source = client.knowledge.upload_file(kb["id"], sys.argv[1])
    else:
        source = client.knowledge.add_text(kb["id"], "FAQ", "Refunds are accepted within 30 days.")
    print(f"Source {source['id']} is {source['status']}")

    # Ingestion runs in the background; wait until it is ready.
    for _ in range(30):
        sources = client.knowledge.sources(kb["id"])["items"]
        status = next(s["status"] for s in sources if s["id"] == source["id"])
        if status != "processing":
            break
        time.sleep(2)
    print(f"Source status: {status}")

    # 2. An agent that answers from that knowledge base.
    agent = client.agents.create(
        "Quickstart support agent",
        instructions="Answer briefly using the knowledge base.",
        knowledge_base_ids=[kb["id"]],
        status="active",
    )
    first = client.agents.chat(agent["id"], "What is the refund policy?")
    print("Agent:", first["reply"])
    follow_up = client.agents.chat(agent["id"], "And after 30 days?", session_id=first["session_id"])
    print("Agent:", follow_up["reply"])

    # 3. Speak the answer.
    audio = client.text_to_speech.create(follow_up["reply"], voice="alloy", format="mp3")
    audio.write_to_file("reply.mp3")
    print(f"Wrote reply.mp3 ({len(audio.content)} bytes)")

    # Clean up.
    client.agents.delete(agent["id"])
    client.knowledge.delete(kb["id"])


if __name__ == "__main__":
    try:
        main()
    except InsufficientCreditsError as e:
        sys.exit(f"Not enough credits: {e.message}")
    except PermissionDeniedError as e:
        sys.exit(f"This key may not do that: {e.message}")
    except RateLimitError as e:
        sys.exit(f"Rate limited; retry in {e.retry_after}s")
    except APIError as e:
        sys.exit(f"VoiceMint API error {e.status}: {e.message}")
