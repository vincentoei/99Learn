import asyncio
import os
import re
import secrets
import time
from pathlib import Path
from typing import Annotated

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from models import (
    GenerationFailure,
    GenerationRequest,
    GenerationSuccess,
    SavedExample,
    SavedExampleFailure,
)
from pipeline import generate_quiz, metadata
from offers import accept_offer, sign_offer
from provider import OpenRouter, PipelineFailure
from generation_jobs import JobState, advance_job

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def create_app(
    transport: httpx.AsyncBaseTransport | None = None, deadline_seconds: float = 90
) -> FastAPI:
    app = FastAPI(title="99Learn", version="0.1.0")

    async def authorize(x_demo_code: str = Header(default="")) -> None:
        configured = os.getenv("DEMO_ACCESS_CODE", "")
        if not configured or not secrets.compare_digest(
            x_demo_code.encode(), configured.encode()
        ):
            raise HTTPException(status_code=403)

    async def authorize_worker(
        x_generation_job_secret: str = Header(default=""),
    ) -> None:
        configured = os.getenv("GENERATION_JOB_SECRET", "")
        if not configured or not secrets.compare_digest(
            x_generation_job_secret.encode(), configured.encode()
        ):
            raise HTTPException(status_code=403)

    def period_failure(request: GenerationRequest) -> JSONResponse | None:
        if request.temporal_scope in ("current", "timeless") and request.period:
            return JSONResponse(
                status_code=422,
                content={
                    "outcome": "clarification",
                    "message": "A fixed Reporting period belongs to Historical learning. Clear the period for Current markets or General principles, or choose Historical learning.",
                    "clarification_field": "temporal_scope",
                },
            )
        if request.temporal_scope == "historical" and not re.search(
            r"(?<!\d)\d{4}(?!\d)", request.period
        ):
            return JSONResponse(
                status_code=422,
                content={
                    "outcome": "clarification",
                    "message": "Enter a historical Reporting period with a year, such as 2021 or Q1 2020, before generating. No generation credits were used.",
                    "clarification_field": "period",
                },
            )
        return None

    @app.post(
        "/api/generation-jobs/prepare",
        response_model=JobState,
        responses={
            403: {"model": GenerationFailure},
            422: {"model": GenerationFailure},
        },
    )
    async def prepare_generation_job(
        request: GenerationRequest, _access: Annotated[None, Depends(authorize)]
    ) -> JobState | JSONResponse:
        failure = period_failure(request)
        if failure:
            return failure
        if request.accept_five_token:
            return JSONResponse(
                status_code=422,
                content={
                    "outcome": "invalid_candidate",
                    "message": "Accept the existing five-Question offer instead of starting another generation job.",
                },
            )
        if not os.getenv("OPENROUTER_API_KEY"):
            return JSONResponse(
                status_code=503,
                content={
                    "outcome": "provider_failure",
                    "message": "Generation is not configured. Ask the demo owner to check the provider configuration.",
                },
            )
        return JobState(request=request, created_at=time.time(), next_stage="preparing")

    @app.post("/api/generation-jobs/advance", response_model=JobState)
    async def advance_generation_job(
        state: JobState, _access: Annotated[None, Depends(authorize_worker)]
    ) -> JobState:
        return await advance_job(state, transport)

    @app.exception_handler(HTTPException)
    async def access_error(_request: object, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "outcome": "access_denied",
                "message": "Enter a valid demo access code. Ask the demo owner if you need one.",
            },
        )

    @app.exception_handler(RequestValidationError)
    async def input_error(
        _request: object, _exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "outcome": "invalid_candidate",
                "message": "Enter a property Topic, five or ten Questions, and easy, medium or hard Difficulty. Check the input lengths and supported values.",
            },
        )

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get(
        "/api/examples/{example_id}",
        response_model=SavedExample,
        response_model_exclude_unset=True,
        responses={503: {"model": SavedExampleFailure}},
    )
    async def saved_example(example_id: str) -> SavedExample | JSONResponse:
        try:
            if example_id not in (
                "valuation-fundamentals",
                "professional-skills",
                "buyer-objections",
            ):
                raise ValueError("Unknown saved example")
            example = SavedExample.model_validate_json(
                (Path(__file__).parent / f"examples/{example_id}.json").read_text()
            )
            if example.id != example_id:
                raise ValueError("Saved example identifier mismatch")
            return example
        except (OSError, ValueError):
            return JSONResponse(
                status_code=503,
                content=SavedExampleFailure().model_dump(),
            )

    @app.post(
        "/api/quizzes",
        response_model=GenerationSuccess,
        responses={
            403: {"model": GenerationFailure},
            422: {"model": GenerationFailure},
            502: {"model": GenerationFailure},
            503: {"model": GenerationFailure},
            504: {"model": GenerationFailure},
        },
    )
    async def generate(
        request: GenerationRequest, _access: Annotated[None, Depends(authorize)]
    ) -> GenerationSuccess | JSONResponse:
        failure_response = period_failure(request)
        if failure_response:
            return failure_response
        key = os.getenv("OPENROUTER_API_KEY", "")
        if not key:
            return JSONResponse(
                status_code=503,
                content={
                    "outcome": "provider_failure",
                    "message": "Generation is not configured. Ask the demo owner to set the server's OpenRouter key.",
                },
            )
        started = time.monotonic()
        async with httpx.AsyncClient(
            transport=transport, timeout=httpx.Timeout(90)
        ) as client:
            provider = OpenRouter(
                client,
                key,
                os.getenv("OPENROUTER_MODEL", "openai/gpt-5.4-mini"),
                expires_at=started + min(deadline_seconds, 90),
            )
            try:
                if request.accept_five_token:
                    return GenerationSuccess(quiz=accept_offer(request, key))
                async with asyncio.timeout(min(deadline_seconds, 90)):
                    quiz = await generate_quiz(
                        provider, started, min(deadline_seconds, 90), request
                    )
                if len(quiz.questions) == 5 and request.count == 10:
                    return JSONResponse(
                        status_code=422,
                        content={
                            "outcome": "offer_five",
                            "message": "Only five Questions passed evidence and validation checks. Accept these five, or narrow your Topic and try for ten. No Quiz has started.",
                            "offer_token": sign_offer(quiz, request, key),
                            "metadata": quiz.metadata.model_dump(mode="json"),
                        },
                    )
                return GenerationSuccess(quiz=quiz)
            except TimeoutError:
                failure = PipelineFailure(
                    "timeout",
                    "Generation reached its 90-second deadline. No Quiz was published. Retry generation.",
                    504,
                )
            except PipelineFailure as exc:
                failure = exc
            return JSONResponse(
                status_code=failure.status,
                content={
                    "outcome": failure.outcome,
                    "message": failure.message,
                    "validation_check": failure.validation_check,
                    "clarification_field": failure.clarification_field,
                    "evidence_reason": failure.evidence_reason,
                    "metadata": metadata(
                        provider, started, min(deadline_seconds, 90)
                    ).model_dump(mode="json"),
                },
            )

    return app


app = create_app()
