"""Browser-test server: real API pipeline with a synthetic provider boundary."""

import json
import os
import asyncio
from pathlib import Path

import httpx
from fastapi.responses import JSONResponse

from main import create_app
from tests.fixtures import fixture_provider, completion

os.environ["DEMO_ACCESS_CODE"] = "browser-test-code"
os.environ["OPENROUTER_API_KEY"] = "fixture-key"


async def provider(request: httpx.Request) -> httpx.Response:
    if audit_path := os.getenv("DURABLE_FIXTURE_AUDIT"):
        with Path(audit_path).open("a") as stream:
            stream.write(
                json.dumps({"method": request.method, "paid_fixture_call": True}) + "\n"
            )
    await asyncio.sleep(float(os.getenv("DURABLE_FIXTURE_DELAY_SECONDS", "0")))
    body = json.loads(request.content)
    result = fixture_provider(request)
    if body.get("response_format", {}).get("json_schema", {}).get("name") == "scope":
        settings = json.loads(body["messages"][1]["content"])
        result = completion(
            json.dumps(
                {
                    "in_domain": True,
                    "location_dependent": settings["topic"]
                    in {
                        "Local property valuation principles",
                        "Historical property valuation",
                    },
                    "geography": settings["geography"] or None,
                    "temporal_scope": "historical"
                    if settings["topic"] == "Historical property valuation"
                    else "timeless",
                    "requested_period": settings["period"] or None,
                }
            )
        )
    if (
        "plugins" in body
        and json.loads(body["messages"][1]["content"])["refinement"]
        == "A narrow Topic with no evidence"
    ):
        result["choices"][0]["message"]["annotations"] = []
    return httpx.Response(200, json=result)


app = create_app(transport=httpx.MockTransport(provider))


@app.middleware("http")
async def uncertain_step_fixture(request, call_next):
    response = await call_next(request)
    if (
        os.getenv("DURABLE_FIXTURE_UNCERTAIN_STEP") == "1"
        and request.url.path == "/api/generation-jobs/advance"
    ):
        # The provider has already been called, but its checkpoint reply is lost.
        return JSONResponse(
            status_code=503, content={"message": "Synthetic lost checkpoint reply"}
        )
    return response
