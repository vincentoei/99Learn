"""Real pipeline with a synthetic provider and serialized durable checkpoints."""

import json
import time
from unittest.mock import AsyncMock

import httpx
import pytest

from generation_jobs import JobState, advance_job
from main import create_app
from models import GenerationRequest
from tests.fixtures import fixture_provider


@pytest.mark.asyncio
async def test_completed_calls_survive_serialization_and_are_not_reissued(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    paid = []

    async def respond(request):
        body = json.loads(request.content)
        paid.append(body)
        return httpx.Response(200, json=fixture_provider(request))

    state = JobState(request=GenerationRequest(), created_at=time.time())
    for _ in range(6):
        state = JobState.model_validate_json(state.model_dump_json())
        before = len(paid)
        state = await advance_job(state, httpx.MockTransport(respond))
        assert len(paid) - before <= 1
        if state.result:
            break
    assert state.result["outcome"] == "success"
    assert len(paid) == 3
    assert len(state.result["quiz"]["questions"]) == 5
    assert len(state.result["quiz"]["metadata"]["calls"]) == 3
    completed = await advance_job(state, httpx.MockTransport(respond))
    assert completed.result == state.result
    assert len(paid) == 3


@pytest.mark.asyncio
async def test_repair_and_review_can_finish_after_old_ninety_second_boundary(
    monkeypatch,
):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    clock = [1_800_000_000.0]
    monkeypatch.setattr("generation_jobs.time.time", lambda: clock[0])
    reviews = 0
    paid = []

    def mutate(body, result):
        nonlocal reviews
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            reviews += 1
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            data["approved"] = reviews > 1
            message["content"] = json.dumps(data)

    async def respond(request):
        paid.append(request)
        return httpx.Response(200, json=fixture_provider(request, mutate))

    state = JobState(request=GenerationRequest(), created_at=clock[0])
    for _ in range(6):
        state = await advance_job(
            JobState.model_validate_json(state.model_dump_json()),
            httpx.MockTransport(respond),
        )
        clock[0] += 25
        if state.result:
            break
    assert state.result["outcome"] == "success", state.result
    assert len(paid) == 5
    assert state.result["quiz"]["metadata"]["elapsed_ms"] >= 100_000


@pytest.mark.asyncio
async def test_expired_job_makes_no_provider_request(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")

    async def forbidden(request):
        raise AssertionError("Expired work must not be billed")

    state = await advance_job(
        JobState(request=GenerationRequest(), created_at=time.time() - 181),
        httpx.MockTransport(forbidden),
    )
    assert state.result["outcome"] == "timeout"
    assert not state.history


@pytest.mark.asyncio
async def test_provider_failure_is_terminal_and_does_not_retry(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    paid = []

    async def respond(request):
        paid.append(request)
        return httpx.Response(503, json={})

    state = await advance_job(
        JobState(request=GenerationRequest(), created_at=time.time()),
        httpx.MockTransport(respond),
    )
    assert state.result["outcome"] == "provider_failure"
    await advance_job(state, httpx.MockTransport(respond))
    assert len(paid) == 1


@pytest.mark.asyncio
async def test_job_admission_requires_code_and_worker_requires_separate_secret(
    monkeypatch,
):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv(
        "GENERATION_JOB_SECRET", "fixture-job-secret-which-is-long-enough"
    )
    paid = []

    async def respond(request):
        paid.append(request)
        return httpx.Response(200, json=fixture_provider(request))

    app = create_app(transport=httpx.MockTransport(respond))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        denied = await client.post("/api/generation-jobs/prepare", json={})
        assert denied.status_code == 403
        admitted = await client.post(
            "/api/generation-jobs/prepare",
            json={},
            headers={"X-Demo-Code": "fixture-code"},
        )
        assert admitted.status_code == 200
        assert paid == []
        forbidden = await client.post(
            "/api/generation-jobs/advance",
            json=admitted.json(),
            headers={"X-Demo-Code": "fixture-code"},
        )
        assert forbidden.status_code == 403
        advanced = await client.post(
            "/api/generation-jobs/advance",
            json=admitted.json(),
            headers={
                "X-Generation-Job-Secret": "fixture-job-secret-which-is-long-enough"
            },
        )
        assert advanced.status_code == 200
        assert len(paid) == 1
        assert advanced.json()["result"] is None
        checkpoint = advanced.json()
        for _ in range(4):
            next_response = await client.post(
                "/api/generation-jobs/advance",
                json=checkpoint,
                headers={
                    "X-Generation-Job-Secret": "fixture-job-secret-which-is-long-enough"
                },
            )
            assert next_response.status_code == 200, next_response.text
            checkpoint = next_response.json()
            if checkpoint["result"]:
                break
        assert checkpoint["result"]["outcome"] == "success"
        assert len(paid) == 3


@pytest.mark.asyncio
async def test_historical_admission_needs_a_year_before_paid_work(monkeypatch):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    app = create_app()
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/generation-jobs/prepare",
            json={"temporal_scope": "historical", "period": "latest"},
            headers={"X-Demo-Code": "fixture-code"},
        )
    assert response.status_code == 422
    assert response.json()["clarification_field"] == "period"


@pytest.mark.asyncio
async def test_current_source_dates_are_checkpointed_not_fetched_on_every_replay(
    monkeypatch,
):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    monkeypatch.setattr(
        "source_dates.public_addresses", AsyncMock(return_value=["93.184.216.34"])
    )
    pages = []
    paid = []

    def mutate(body, result):
        stage = body.get("response_format", {}).get("json_schema", {}).get("name")
        message = result["choices"][0]["message"]
        if stage == "scope":
            message["content"] = json.dumps(
                {
                    "in_domain": True,
                    "location_dependent": True,
                    "geography": "Singapore",
                    "temporal_scope": "current",
                    "requested_period": None,
                }
            )
        elif "plugins" in body:
            for annotation in message["annotations"]:
                annotation["url_citation"]["content"] += (
                    " Singapore residential price index for Q3 2026."
                )
        elif stage == "review":
            data = json.loads(message["content"])
            for assessment in data["sources"]:
                assessment.update(
                    authority="government",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period="Q3 2026",
                )
            message["content"] = json.dumps(data)

    async def respond(request):
        if request.method == "GET":
            pages.append(request)
            return httpx.Response(
                200,
                text='<meta itemprop="datePublished" content="2026-10-23">',
                headers={"content-type": "text/html"},
            )
        paid.append(request)
        return httpx.Response(200, json=fixture_provider(request, mutate))

    state = JobState(
        request=GenerationRequest(
            topic="Current Singapore residential prices",
            geography="Singapore",
            temporal_scope="current",
        ),
        created_at=time.time(),
    )
    for _ in range(6):
        state = await advance_job(
            JobState.model_validate_json(state.model_dump_json()),
            httpx.MockTransport(respond),
        )
        if state.result:
            break
    assert state.result["outcome"] == "success", state.result
    assert len(paid) == 4
    assert len(pages) == 5
    assert all(
        source["publication_date"] == "2026-10-23"
        for source in state.result["quiz"]["sources"]
    )
