"""Temporary hosted verification entrypoint; never imported by backend/main.py.

The preparation script copies the unmodified production main.py to application.py
and installs this file as the temporary deployment's main.py. No real provider
credentials or network transport are used.
"""

import asyncio
import json
import os
import secrets
import time

import httpx
from fastapi import Header, HTTPException

from application import create_app

os.environ["OPENROUTER_API_KEY"] = "deadline-fixture-no-live-key"


async def slow_provider(request: httpx.Request) -> httpx.Response:
    started = time.monotonic()
    print(json.dumps({"fixture_event": "provider_started"}), flush=True)
    try:
        await asyncio.sleep(120)
    except asyncio.CancelledError:
        print(
            json.dumps(
                {
                    "fixture_event": "provider_cancelled",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "request_read_timeout": request.extensions["timeout"]["read"],
                }
            ),
            flush=True,
        )
        raise
    return httpx.Response(500, json={"error": "Fixture unexpectedly completed"})


app = create_app(transport=httpx.MockTransport(slow_provider))


@app.get("/__verification/function-deadline", include_in_schema=False)
async def function_deadline(x_demo_code: str = Header(default="")) -> dict[str, bool]:
    """Bypass only the app deadline to observe Vercel's actual 95s ceiling."""
    configured = os.environ.get("DEMO_ACCESS_CODE", "")
    if not configured or not secrets.compare_digest(
        x_demo_code.encode(), configured.encode()
    ):
        raise HTTPException(status_code=403)
    print(json.dumps({"fixture_event": "function_ceiling_started"}), flush=True)
    await asyncio.sleep(120)
    return {"unexpected_completion": True}
