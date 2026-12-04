"""One paid call per durable step, using the existing validated pipeline.

Completed calls are replayed locally, never sent again. The workflow service
checkpoints each returned state and admits each step at most once. Source-page
verification is checkpointed too. Raw checkpoints are server-only.
"""

import hashlib
import json
import logging
import os
import time
from datetime import datetime, timezone
from typing import Annotated, Any

import httpx
from pydantic import BaseModel, Field, field_validator

from models import CallRecord, Contract, GenerationRequest, Source
from offers import sign_offer
from pipeline import generate_quiz, metadata
from provider import OpenRouter, PipelineFailure

JOB_SECONDS = 180
CALL_SECONDS = 75
logger = logging.getLogger("99learn.generation_jobs")


class CompletedCall(Contract):
    signature: str
    record: CallRecord
    message: dict[str, Any]


class JobState(Contract):
    request: GenerationRequest
    created_at: float
    history: Annotated[list[CompletedCall], Field(max_length=5)] = []
    sources: list[Source] = []
    next_stage: str = "scope"
    result: dict[str, Any] | None = None

    @field_validator("sources", mode="before")
    @classmethod
    def restore_sources(cls, value: Any) -> Any:
        # FastAPI parses JSON into Python objects before strict validation.
        # Re-enter JSON validation for the checkpoint's ISO date fields.
        if isinstance(value, list):
            return [
                Source.model_validate_json(json.dumps(source))
                if isinstance(source, dict)
                else source
                for source in value
            ]
        return value


class NextCall(Exception):
    def __init__(self, stage: str) -> None:
        self.stage = stage


class CheckpointProvider(OpenRouter):
    def __init__(
        self, client: httpx.AsyncClient, key: str, model: str, state: JobState
    ) -> None:
        remaining = min(CALL_SECONDS, state.created_at + JOB_SECONDS - time.time())
        super().__init__(
            client, key, model, expires_at=time.monotonic() + max(0, remaining)
        )
        self.state = state
        self.position = 0
        self.called = False

    async def complete(
        self,
        stage: str,
        system: str,
        content: str,
        max_tokens: int,
        schema: type[BaseModel] | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        shape = schema.model_json_schema() if isinstance(schema, type) else schema
        signature = hashlib.sha256(
            json.dumps(
                [stage, system, content, max_tokens, shape], sort_keys=True
            ).encode()
        ).hexdigest()
        if self.position < len(self.state.history):
            completed = self.state.history[self.position]
            if completed.signature != signature:
                raise PipelineFailure(
                    "provider_failure",
                    "Generation could not safely resume its saved work. No additional provider call was made.",
                )
            self.position += 1
            self.calls.append(completed.record)
            return completed.message
        if self.called:
            raise NextCall(stage)
        self.called = True
        self.position += 1
        message = await super().complete(stage, system, content, max_tokens, schema)
        message = {
            name: message[name]
            for name in ("content", "annotations", "refusal")
            if name in message
        }
        self.state.history.append(
            CompletedCall(signature=signature, record=self.calls[-1], message=message)
        )
        return message


async def advance_job(
    state: JobState, transport: httpx.AsyncBaseTransport | None = None
) -> JobState:
    if state.result is not None:
        return state
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key:
        state.result = {
            "outcome": "provider_failure",
            "message": "Generation is not configured. Ask the demo owner to check the provider configuration.",
        }
        return state
    if time.time() >= state.created_at + JOB_SECONDS:
        state.result = {
            "outcome": "timeout",
            "message": "Generation reached its three-minute limit. No Quiz was published. Your settings are preserved; you can play a saved example.",
        }
        return state
    started = time.monotonic() - (time.time() - state.created_at)
    async with httpx.AsyncClient(transport=transport, timeout=CALL_SECONDS) as client:
        provider = CheckpointProvider(
            client, key, os.getenv("OPENROUTER_MODEL", "openai/gpt-5.4-mini"), state
        )
        try:
            quiz = await generate_quiz(
                provider,
                started,
                JOB_SECONDS,
                state.request,
                state.sources,
                datetime.fromtimestamp(state.created_at, timezone.utc).date(),
            )
            if len(quiz.questions) == 5 and state.request.count == 10:
                state.result = {
                    "outcome": "offer_five",
                    "message": "Only five Questions passed evidence and validation checks. Accept these five, or narrow your Topic and try for ten. No Quiz has started.",
                    "offer_token": sign_offer(quiz, state.request, key),
                    "metadata": quiz.metadata.model_dump(mode="json"),
                }
            else:
                state.result = {
                    "outcome": "success",
                    "quiz": quiz.model_dump(mode="json"),
                }
        except NextCall as next_call:
            state.next_stage = next_call.stage
        except PipelineFailure as failure:
            state.result = {
                "outcome": failure.outcome,
                "message": failure.message,
                "validation_check": failure.validation_check,
                "clarification_field": failure.clarification_field,
                "evidence_reason": failure.evidence_reason,
                "metadata": metadata(provider, started, JOB_SECONDS).model_dump(
                    mode="json"
                ),
            }
        logger.info(
            "generation_job stage=%s calls=%d outcome=%s elapsed_ms=%d",
            state.next_stage,
            len(provider.calls),
            state.result.get("outcome") if state.result else "running",
            round((time.monotonic() - started) * 1000),
        )
        if state.result:
            state.next_stage = "complete"
        return state
