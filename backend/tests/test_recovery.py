"""Issue #3 behavior through the API, with no paid provider requests."""

import json

import httpx
import pytest

from main import create_app
from provider import OpenRouter, PipelineFailure
from tests.test_generation import generate_with_fixture
from tests.fixtures import fixture_provider


@pytest.mark.asyncio
async def test_duplicate_choices_with_different_spacing_are_rejected(monkeypatch):
    def mutate(body, result):
        if (
            "plugins" not in body
            and body["response_format"]["json_schema"]["name"] == "candidate"
        ):
            data = json.loads(result["choices"][0]["message"]["content"])
            choices = data["questions"][0]["choices"]
            choices[1]["text"] = choices[0]["text"].replace(" ", "  ").upper()
            result["choices"][0]["message"]["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["validation_check"] == "question_schema"
    assert "quiz" not in response.json()
    assert len(calls) == 3


@pytest.mark.asyncio
async def test_failed_paid_attempts_count_toward_the_hard_five_call_limit():
    requests = []

    async def fail(request):
        requests.append(request)
        return httpx.Response(503)

    async with httpx.AsyncClient(transport=httpx.MockTransport(fail)) as client:
        provider = OpenRouter(client, "fixture-key", "fixture-model")
        for _ in range(5):
            with pytest.raises(PipelineFailure) as failure:
                await provider.complete("research", "data", "data", 10)
            assert failure.value.outcome == "provider_failure"
        with pytest.raises(PipelineFailure) as exhausted:
            await provider.complete("research", "data", "data", 10)
    assert exhausted.value.outcome == "call_limit"
    assert len(requests) == len(provider.calls) == 5
    assert all(call.status == "failed" for call in provider.calls)


@pytest.mark.asyncio
async def test_each_external_request_gets_only_the_remaining_deadline(monkeypatch):
    import asyncio

    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    timeouts = []

    async def respond(request):
        timeouts.append(request.extensions["timeout"]["read"])
        await asyncio.sleep(0.01)
        return httpx.Response(200, json=fixture_provider(request))

    app = create_app(transport=httpx.MockTransport(respond), deadline_seconds=1)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "fixture-code"}
        )
    assert response.status_code == 200
    assert 0 < timeouts[2] < timeouts[1] < timeouts[0] <= 1


@pytest.mark.asyncio
async def test_oversized_provider_output_is_withheld_without_retry(monkeypatch):
    def mutate(body, result):
        result["choices"][0]["message"]["content"] = "x" * 1_000_001

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.json()["outcome"] == "provider_failure"
    assert "quiz" not in response.json()
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_provider_read_timeout_is_reported_as_timeout(monkeypatch):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")

    async def fail(request):
        raise httpx.ReadTimeout("private provider detail", request=request)

    app = create_app(transport=httpx.MockTransport(fail))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "fixture-code"}
        )
    assert response.json()["outcome"] == "timeout"
    assert "private provider detail" not in response.text
    assert len(response.json()["metadata"]["calls"]) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,source,outcome",
    [
        (403, "openrouter_key_limit", "credits_exhausted"),
        (403, "openrouter_workspace_budget", "credits_exhausted"),
        (402, "openrouter_in_flight_budget", "provider_failure"),
    ],
)
async def test_provider_budget_metadata_changes_the_recovery_advice(
    monkeypatch, status, source, outcome
):
    def mutate(body, result):
        result.clear()
        result["error"] = {
            "code": status,
            "message": "private provider body",
            "metadata": {"limit_source": source},
        }

    response, calls = await generate_with_fixture(monkeypatch, mutate, status=status)
    assert response.json()["outcome"] == outcome
    assert "private provider body" not in response.text
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "check",
    [
        "supported",
        "single_answer",
        "distinct_learning_point",
        "easy_english",
        "suitable_source",
    ],
)
async def test_repair_rejection_never_publishes_a_partial_quiz(monkeypatch, check):
    def mutate(body, result):
        if (
            "plugins" not in body
            and body["response_format"]["json_schema"]["name"] == "review"
        ):
            data = json.loads(result["choices"][0]["message"]["content"])
            data["questions"][0][check] = False
            result["choices"][0]["message"]["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["outcome"] == "evidence_shortfall"
    assert response.json()["validation_check"] == "review_rejected"
    assert "quiz" not in response.json()
    assert len(calls) == 5


@pytest.mark.asyncio
async def test_topic_refinement_reaches_research_generation_and_review(monkeypatch):
    response, calls = await generate_with_fixture(
        monkeypatch, payload={"refinement": "Focus on comparable sales"}
    )
    assert response.status_code == 200
    assert len(calls) == 4
    for call in calls:
        assert (
            json.loads(call["messages"][1]["content"])["refinement"]
            == "Focus on comparable sales"
        )


@pytest.mark.asyncio
async def test_a_structurally_invalid_draft_can_be_repaired_but_requires_review(
    monkeypatch,
):
    candidates = 0

    def mutate(body, result):
        nonlocal candidates
        if (
            "plugins" not in body
            and body["response_format"]["json_schema"]["name"] == "candidate"
        ):
            candidates += 1
            if candidates == 1:
                result["choices"][0]["message"]["content"] = '{"questions": []}'

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 200
    assert len(calls) == 4
    assert [c["stage"] for c in response.json()["quiz"]["metadata"]["calls"]] == [
        "research",
        "generation",
        "repair",
        "re_review",
    ]


@pytest.mark.asyncio
async def test_exhausted_call_allowance_blocks_external_work(monkeypatch):
    # Simulate earlier paid attempts consuming the allowance at the boundary.
    monkeypatch.setattr("provider.MAX_MODEL_CALLS", 2)
    response, calls = await generate_with_fixture(monkeypatch)
    assert response.json()["outcome"] == "call_limit"
    assert "quiz" not in response.json()
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_deadline_is_shared_across_stages_and_shrinks_external_timeouts(
    monkeypatch,
):
    response, calls = await generate_with_fixture(
        monkeypatch, deadline=0.07, delay=0.04
    )
    assert response.status_code == 504
    assert response.json()["outcome"] == "timeout"
    assert "quiz" not in response.json()
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_expired_deadline_starts_no_paid_request(monkeypatch):
    response, calls = await generate_with_fixture(monkeypatch, deadline=0)
    assert response.json()["outcome"] == "timeout"
    assert "quiz" not in response.json()
    assert calls == []


@pytest.mark.asyncio
async def test_rejected_ambiguous_quiz_is_repaired_and_independently_reviewed(
    monkeypatch,
):
    reviews = 0

    def mutate(body, result):
        nonlocal reviews
        if "plugins" in body:
            return
        if body["response_format"]["json_schema"]["name"] == "review":
            reviews += 1
            if reviews == 1:
                data = json.loads(result["choices"][0]["message"]["content"])
                data["questions"][0]["single_answer"] = False
                result["choices"][0]["message"]["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 200, response.text
    quiz = response.json()["quiz"]
    assert len(quiz["questions"]) == 5
    assert [c["stage"] for c in quiz["metadata"]["calls"]] == [
        "research",
        "generation",
        "review",
        "repair",
        "re_review",
    ]
    assert len(calls) == 5
    repair = json.loads(calls[3]["messages"][1]["content"])
    assert repair["review"]["questions"][0]["single_answer"] is False
    assert [{**source, "context": None} for source in quiz["sources"]] == repair[
        "sources"
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,outcome",
    [
        (401, "provider_failure"),
        (402, "credits_exhausted"),
        (403, "provider_failure"),
        (429, "provider_failure"),
        (503, "provider_failure"),
        (504, "timeout"),
    ],
)
async def test_provider_errors_have_actionable_outcomes_without_retries(
    monkeypatch, status, outcome
):
    response, calls = await generate_with_fixture(monkeypatch, status=status)
    assert response.json()["outcome"] == outcome
    assert "quiz" not in response.json()
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "finish,refusal,outcome",
    [
        ("length", None, "incomplete_output"),
        ("stop", "No", "refused"),
        ("content_filter", None, "refused"),
    ],
)
async def test_refused_or_incomplete_output_is_never_repaired(
    monkeypatch, finish, refusal, outcome
):
    def mutate(body, result):
        result["choices"][0]["finish_reason"] = finish
        result["choices"][0]["message"]["refusal"] = refusal

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.json()["outcome"] == outcome
    assert "quiz" not in response.json()
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_weak_distractors_are_withheld_even_when_review_approves(monkeypatch):
    def mutate(body, result):
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            message = result["choices"][0]["message"]
            verdict = json.loads(message["content"])
            verdict["approved"] = True
            verdict["questions"][0]["plausible_distractors"] = False
            message["content"] = json.dumps(verdict)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["validation_check"] == "review_rejected"
    assert "quiz" not in response.json()
    assert len(calls) == 5
