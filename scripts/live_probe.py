"""One bounded public-API attempt using the real OpenRouter transport.

Run from the repository root: uv run --directory backend python ../scripts/live_probe.py
Never records credentials or request headers. Retains structured candidates for diagnosis.
"""

import argparse
import asyncio
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from main import create_app
from pipeline import retain_sources


class RecordingTransport(httpx.AsyncBaseTransport):
    def __init__(self):
        self.inner = httpx.AsyncHTTPTransport(retries=0)
        self.records = []
        self.source_fetches = []

    async def handle_async_request(self, request):
        if request.method == "GET":
            response = await self.inner.handle_async_request(request)
            self.source_fetches.append({
                "host": request.headers.get("host"),
                "path": request.url.path,
                "http_status": response.status_code,
            })
            return response
        started = time.monotonic()
        record = {
            "request_payload": json.loads(request.content),
            "http_status": None,
            "elapsed_ms": None,
            "model": None,
            "usage": {},
            "sources": [],
            "provider_error": None,
        }
        self.records.append(record)
        try:
            response = await self.inner.handle_async_request(request)
            record["http_status"] = response.status_code
            raw = await response.aread()
            try:
                data = json.loads(raw)
                if response.status_code != 200:
                    record["provider_error"] = data.get("error", {}).get(
                        "message", "Unspecified provider error"
                    )
                if response.status_code == 200:
                    record["model"] = data.get("model")
                    usage = data.get("usage", {})
                    record["usage"] = {
                        k: usage[k]
                        for k in (
                            "prompt_tokens",
                            "completion_tokens",
                            "total_tokens",
                            "cost",
                        )
                        if isinstance(usage.get(k), (int, float))
                    }
                    message = data.get("choices", [{}])[0].get("message", {})
                    record["provider_response"] = {
                        "model": record["model"],
                        "provider": data.get("provider"),
                        "usage": record["usage"],
                        "choices": [
                            {
                                "finish_reason": data["choices"][0].get(
                                    "finish_reason"
                                ),
                                "message": {
                                    name: message[name]
                                    for name in (
                                        "role",
                                        "content",
                                        "annotations",
                                        "refusal",
                                    )
                                    if name in message
                                },
                            }
                        ],
                    }
                    record["sources"] = [
                        s.model_dump(mode="json") for s in retain_sources(message)
                    ]
                    if len(self.records) > 1:
                        record["structured_output"] = json.loads(
                            message.get("content", "null")
                        )
            except (ValueError, KeyError, TypeError, IndexError):
                pass
            return httpx.Response(
                response.status_code,
                content=raw,
                headers={
                    k: v
                    for k, v in response.headers.items()
                    if k.lower() not in {"content-encoding", "content-length"}
                },
            )
        finally:
            record["elapsed_ms"] = round((time.monotonic() - started) * 1000)

    async def aclose(self):
        await self.inner.aclose()


async def run_probe(payload):
    """Exercise the public API once; caller decides where sanitized evidence lives."""
    transport = RecordingTransport()
    app = create_app(transport=transport)
    started = time.monotonic()
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://local-probe"
    ) as client:
        response = await client.post(
            "/api/quizzes",
            json=payload,
            headers={"X-Demo-Code": os.environ.get("DEMO_ACCESS_CODE", "")},
            timeout=95,
        )
    await transport.aclose()
    result = {
        "kind": "real_openrouter_attempt",
        "request": payload,
        "attempted_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_ms": round((time.monotonic() - started) * 1000),
        "http_status": response.status_code,
        "provider_records": transport.records,
        "source_fetches": transport.source_fetches,
        "response": response.json(),
    }
    serialized = json.dumps(result)
    for name in ("OPENROUTER_API_KEY", "DEMO_ACCESS_CODE"):
        value = os.environ.get(name)
        if value:
            serialized = serialized.replace(value, "[REDACTED]")
    return json.loads(serialized)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--request-json",
        type=Path,
        help="Optional GenerationRequest JSON file; no credentials",
    )
    args = parser.parse_args()
    payload = json.loads(args.request_json.read_text()) if args.request_json else {}
    result = await run_probe(payload)
    serialized = json.dumps(result, indent=2)
    destination = (
        args.output
        or Path(__file__).resolve().parents[1] / "docs/evidence/live-probe.json"
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(serialized + "\n")
    print(
        json.dumps(
            {
                "artifact": str(destination),
                "outcome": result["response"]["outcome"],
                "elapsed_ms": result["elapsed_ms"],
                "calls": len(result["provider_records"]),
                "retained_sources": sum(len(r["sources"]) for r in result["provider_records"]),
            }
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
