import asyncio
import json
import time
from typing import Any

import httpx
from pydantic import BaseModel

from models import (
    CallRecord,
    FailureOutcome,
    ValidationCheck,
    ClarificationField,
    EvidenceReason,
)

ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
MAX_MODEL_CALLS = 5


class PipelineFailure(Exception):
    def __init__(
        self,
        outcome: FailureOutcome,
        message: str,
        status: int = 502,
        *,
        validation_check: ValidationCheck | None = None,
        clarification_field: ClarificationField | None = None,
        evidence_reason: EvidenceReason | None = None,
    ):
        self.outcome, self.message, self.status = outcome, message, status
        self.validation_check = validation_check
        self.clarification_field = clarification_field
        self.evidence_reason = evidence_reason


class OpenRouter:
    """Bound all paid attempts, including failures; never retry or fall back."""

    def __init__(
        self,
        client: httpx.AsyncClient,
        key: str,
        model: str,
        *,
        expires_at: float | None = None,
    ):
        self.client, self.key, self.model = client, key, model
        self.calls: list[CallRecord] = []
        self.expires_at = (
            expires_at if expires_at is not None else time.monotonic() + 90
        )

    async def complete(
        self,
        stage: str,
        system: str,
        content: str,
        max_tokens: int,
        schema: type[BaseModel] | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if len(self.calls) >= MAX_MODEL_CALLS:
            raise PipelineFailure(
                "call_limit",
                "Generation used its five-call allowance. No Quiz was published. Refine the Topic before starting another attempt.",
                422,
            )
        remaining = self.expires_at - time.monotonic()
        if remaining <= 0:
            raise PipelineFailure(
                "timeout",
                "Generation reached its deadline. No Quiz was published. Try again when ready.",
                504,
            )
        reasoning_effort = (
            "medium"
            if stage in ("generation", "review", "repair", "re_review")
            else "low"
        )
        payload: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "reasoning": {"effort": reasoning_effort},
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
                    "name": (
                        "candidate"
                        if stage in ("generation", "repair")
                        else "scope"
                        if stage == "scope"
                        else "review"
                    ),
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
            reasoning_effort=reasoning_effort,
            elapsed_ms=0,
            status="failed",
            usage={},
        )
        self.calls.append(record)
        started = time.monotonic()
        try:
            async with (
                asyncio.timeout(remaining),
                self.client.stream(
                    "POST",
                    ENDPOINT,
                    json=payload,
                    headers={"Authorization": f"Bearer {self.key}"},
                    timeout=httpx.Timeout(remaining),
                ) as response,
            ):
                raw = bytearray()
                async for chunk in response.aiter_bytes():
                    raw.extend(chunk)
                    if len(raw) > 1_000_000:
                        raise PipelineFailure(
                            "provider_failure",
                            "Provider output exceeded the limit. Retry generation.",
                        )
                if response.status_code != 200:
                    limit_source = None
                    try:
                        error_data = json.loads(raw)
                        if isinstance(error_data, dict):
                            error = error_data.get("error")
                            if isinstance(error, dict) and isinstance(
                                error.get("metadata"), dict
                            ):
                                limit_source = error["metadata"].get("limit_source")
                    except (ValueError, TypeError):
                        pass
                    if (
                        response.status_code == 402
                        and limit_source == "openrouter_in_flight_budget"
                    ):
                        raise PipelineFailure(
                            "provider_failure",
                            "The provider's concurrent spending allowance is busy. Wait for running requests to finish before explicitly trying again.",
                        )
                    if response.status_code == 402 or (
                        response.status_code == 403
                        and limit_source
                        in (
                            "openrouter_key_limit",
                            "openrouter_guardrail_budget",
                            "openrouter_workspace_budget",
                        )
                    ):
                        raise PipelineFailure(
                            "credits_exhausted",
                            "Provider credits or the key spending allowance are exhausted. Ask the demo owner to check the budget before trying again.",
                        )
                    if response.status_code in (408, 504):
                        raise PipelineFailure(
                            "timeout",
                            "The provider timed out. No Quiz was published. Try again when ready.",
                            504,
                        )
                    if response.status_code in (401, 403):
                        raise PipelineFailure(
                            "provider_failure",
                            "The provider denied the server key or model access. Ask the demo owner to check provider credentials and permissions.",
                        )
                    if response.status_code == 429:
                        raise PipelineFailure(
                            "provider_failure",
                            "The provider is rate limited. Wait before explicitly trying again.",
                        )
                    raise PipelineFailure(
                        "provider_failure",
                        "The provider is unavailable. Try again later; ask the demo owner to check model availability if it continues.",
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
                details = usage.get("completion_tokens_details")
                if isinstance(details, dict):
                    tokens = details.get("reasoning_tokens")
                    if (
                        isinstance(tokens, int)
                        and not isinstance(tokens, bool)
                        and tokens >= 0
                    ):
                        record.usage["reasoning_tokens"] = tokens
            choice = data["choices"][0]
            if not isinstance(choice, dict) or not isinstance(
                choice.get("message"), dict
            ):
                raise ValueError("Expected a provider message object")
            finish = choice.get("finish_reason")
            record.finish_reason = (
                finish
                if finish in ("stop", "length", "content_filter", "tool_calls", "error")
                else "unknown"
            )
            if (
                choice["message"].get("refusal")
                or choice.get("finish_reason") == "content_filter"
            ):
                raise PipelineFailure(
                    "refused",
                    "The provider refused this request. Refine the Topic within the property industry before trying again.",
                )
            if choice.get("finish_reason") != "stop":
                raise PipelineFailure(
                    "incomplete_output",
                    f"The provider could not finish {stage.replace('_', ' ')}. "
                    + (
                        "Its output allowance was reached. "
                        if finish == "length"
                        else ""
                    )
                    + "No Quiz was published. Try five Questions or refine the Topic before explicitly trying again.",
                )
            record.status = "complete"
            return dict(choice["message"])
        except (TimeoutError, httpx.TimeoutException) as exc:
            raise PipelineFailure(
                "timeout",
                "Generation reached its deadline or the provider timed out. No Quiz was published. Try again when ready.",
                504,
            ) from exc
        except (KeyError, IndexError, TypeError, ValueError, httpx.HTTPError) as exc:
            raise PipelineFailure(
                "provider_failure",
                "The provider returned an unavailable or unreadable response. Retry generation.",
            ) from exc
        finally:
            record.elapsed_ms = round((time.monotonic() - started) * 1000)
