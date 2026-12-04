"""Browser-test server: real API pipeline with a synthetic provider boundary."""

import os

import httpx

from main import create_app
from tests.fixtures import fixture_provider

os.environ["DEMO_ACCESS_CODE"] = "browser-test-code"
os.environ["OPENROUTER_API_KEY"] = "fixture-key"


async def provider(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json=fixture_provider(request))


app = create_app(transport=httpx.MockTransport(provider))
