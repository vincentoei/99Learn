import json
import time
from typing import Any

import httpx
from pydantic import BaseModel

from models import CallRecord, FailureOutcome, ValidationCheck

ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"


class PipelineFailure(Exception):
    def __init__(
        self,
        outcome: FailureOutcome,
        message: str,
        status: int = 502,
        *,
        validation_check: ValidationCheck | None = None,
    ):
        self.outcome, self.message, self.status = outcome, message, status
        self.validation_check = validation_check


class OpenRouter:
    """One paid request per stage; no automatic retry, repair or model fallback."""

    def __init__(self, client: httpx.AsyncClient, key: str, model: str):
        self.client, self.key, self.model = client, key, model
        self.calls: list[CallRecord] = []

    async def complete(
        self,
        stage: str,
        system: str,
        content: str,
        max_tokens: int,
        schema: type[BaseModel] | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "reasoning": {"effort": "low"},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": content},
            ],
            "provider": {"require_parameters": True, "allow_fallbacks": False},
        }
        if schema:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "candidate" if stage == "generation" else "review",
                    "strict": True,
                    "schema": schema
                    if isinstance(schema, dict)
                    else schema.model_json_schema(),
                },
            }
        else:
            payload["plugins"] = [{"id": "web", "engine": "exa", "max_results": 5}]
        record = CallRecord(
            stage=stage,
            requested_model=self.model,
            actual_model=None,
            provider=None,
            max_tokens=max_tokens,
            temperature=None,
            reasoning_effort="low",
            elapsed_ms=0,
            status="failed",
            usage={},
        )
        self.calls.append(record)
        started = time.monotonic()
        try:
            async with self.client.stream(
                "POST",
                ENDPOINT,
                json=payload,
                headers={"Authorization": f"Bearer {self.key}"},
            ) as response:
                if response.status_code != 200:
                    message = "The provider rejected generation. Ask the demo owner to check credits, model availability and settings; then retry."
                    raise PipelineFailure("provider_failure", message)
                raw = bytearray()
                async for chunk in response.aiter_bytes():
                    raw.extend(chunk)
                    if len(raw) > 1_000_000:
                        raise PipelineFailure(
                            "provider_failure",
                            "Provider output exceeded the limit. Retry generation.",
                        )
            data: dict[str, Any] = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("Expected a provider response object")
            record.actual_model = (
                data.get("model") if isinstance(data.get("model"), str) else None
            )
            record.provider = (
                data.get("provider") if isinstance(data.get("provider"), str) else None
            )
            usage = data.get("usage", {})
            if isinstance(usage, dict):
                record.usage = {
                    k: usage[k]
                    for k in (
                        "prompt_tokens",
                        "completion_tokens",
                        "total_tokens",
                        "cost",
                    )
                    if isinstance(usage.get(k), (int, float))
                }
            choice = data["choices"][0]
            if not isinstance(choice, dict) or not isinstance(
                choice.get("message"), dict
            ):
                raise ValueError("Expected a provider message object")
            if choice.get("finish_reason") != "stop" or choice["message"].get(
                "refusal"
            ):
                raise PipelineFailure(
                    "provider_failure",
                    "The provider refused or returned incomplete output. Retry generation.",
                )
            record.status = "complete"
            return dict(choice["message"])
        except (KeyError, IndexError, TypeError, ValueError, httpx.HTTPError) as exc:
            raise PipelineFailure(
                "provider_failure",
                "The provider returned an unavailable or unreadable response. Retry generation.",
            ) from exc
        finally:
            record.elapsed_ms = round((time.monotonic() - started) * 1000)
