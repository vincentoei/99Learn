import asyncio
import json
from unittest.mock import AsyncMock

import httpx
import pytest
from main import create_app
from tests.fixtures import fixture_provider


@pytest.mark.asyncio
@pytest.mark.parametrize("code", [None, "wrong"])
async def test_rejected_access_code_makes_zero_provider_requests(monkeypatch, code):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    calls = []

    async def provider(request):
        calls.append(request)
        raise AssertionError("Rejected access must never reach provider")

    app = create_app(transport=httpx.MockTransport(provider))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        headers = {"X-Demo-Code": code} if code is not None else {}
        response = await client.post("/api/quizzes", json={}, headers=headers)
    assert response.status_code == 403
    assert response.json()["outcome"] == "access_denied"
    assert calls == []


@pytest.mark.asyncio
async def test_default_quiz_retains_evidence_and_requires_positive_review(monkeypatch):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    calls = []

    async def provider(request):
        calls.append(json.loads(request.content))
        return httpx.Response(200, json=fixture_provider(request))

    app = create_app(transport=httpx.MockTransport(provider))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "fixture-code"}
        )
    assert response.status_code == 200, response.text
    quiz = response.json()["quiz"]
    assert len(quiz["questions"]) == 5
    assert quiz["difficulty"] == "easy"
    assert quiz["sources"][0]["publication_date"] is None
    assert quiz["sources"][0]["passages"][0]["text"].startswith("Comparable sales use")
    assert [call["stage"] for call in quiz["metadata"]["calls"]] == [
        "research",
        "generation",
        "review",
    ]
    assert len(calls) == 3
    assert calls[0]["plugins"] == [{"id": "web", "engine": "exa", "max_results": 5}]
    assert "fixture-key" not in response.text
    assert "fixture-code" not in response.text


async def generate_with_fixture(
    monkeypatch,
    mutate=None,
    status=200,
    deadline=90,
    delay=0,
    payload=None,
    code="fixture-code",
    source_html=None,
):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    calls = []
    # Source-date lookups use the same HTTP boundary; never perform real DNS.
    monkeypatch.setattr(
        "source_dates.public_addresses", AsyncMock(return_value=["93.184.216.34"])
    )

    async def provider(request):
        if request.method == "GET":
            return httpx.Response(
                200 if source_html else 404,
                text=source_html or "",
                headers={"content-type": "text/html"},
            )
        calls.append(json.loads(request.content))
        await asyncio.sleep(delay)
        return httpx.Response(status, json=fixture_provider(request, mutate))

    app = create_app(transport=httpx.MockTransport(provider), deadline_seconds=deadline)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json=payload or {}, headers={"X-Demo-Code": code}
        )
    return response, calls


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "annotations",
    [
        [],
        None,
        [
            {
                "type": "url_citation",
                "url_citation": {"url": "https://example.org", "title": "No excerpt"},
            }
        ],
    ],
)
async def test_research_prose_without_returned_passages_is_a_shortfall(
    monkeypatch, annotations
):
    def mutate(body, result):
        result["choices"][0]["message"]["annotations"] = annotations
        result["choices"][0]["message"]["content"] = (
            "A model-written summary claiming everything is supported."
        )

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["outcome"] == "evidence_shortfall"
    assert "quiz" not in response.json()
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fault",
    [
        "bad_reference",
        "fake_quote",
        "duplicate_choice",
        "bad_answer",
        "four_questions",
        "duplicate_question",
        "negative_review",
        "missing_review",
        "failed_review_check",
        "coerced_review",
        "incomplete_output",
        "refusal",
    ],
)
async def test_persistently_invalid_candidates_are_withheld_after_bounded_repair(
    monkeypatch, fault
):
    def mutate(body, result):
        if "plugins" in body:
            return
        message = result["choices"][0]["message"]
        data = json.loads(message["content"])
        stage = body["response_format"]["json_schema"]["name"]
        if stage == "candidate":
            question = data["questions"][0]
            if fault == "bad_reference":
                question["citations"][0]["passage_id"] = "invented"
            elif fault == "fake_quote":
                question["citations"][0]["quote"] = (
                    "Invented evidence which is nowhere in the Source."
                )
            elif fault == "duplicate_choice":
                question["choices"][1]["text"] = question["choices"][0]["text"].upper()
            elif fault == "bad_answer":
                question["correct_choice_id"] = "Z"
            elif fault == "four_questions":
                data["questions"].pop()
            elif fault == "duplicate_question":
                data["questions"][1]["text"] = question["text"]
            elif fault == "incomplete_output":
                result["choices"][0]["finish_reason"] = "length"
            elif fault == "refusal":
                message["refusal"] = "Cannot do this"
        else:
            if fault == "negative_review":
                data["approved"] = False
            elif fault == "missing_review":
                data["questions"][1]["question_id"] = "q1"
            elif fault == "coerced_review":
                data["approved"] = "yes"
            elif fault == "failed_review_check":
                data["questions"][0]["supported"] = False
        message["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code in (422, 502)
    assert response.json()["outcome"] in (
        "invalid_candidate",
        "evidence_shortfall",
        "refused",
        "incomplete_output",
    )
    assert "quiz" not in response.json()
    checks = {
        "bad_reference": "evidence_reference",
        "fake_quote": "question_schema",
        "four_questions": "question_schema",
        "duplicate_question": "question_wording",
        "negative_review": "review_rejected",
        "coerced_review": "review_schema",
    }
    if fault in checks:
        assert response.json()["validation_check"] == checks[fault]
    assert len(calls) <= 5


@pytest.mark.asyncio
async def test_provider_failure_is_actionable_and_not_retried(monkeypatch):
    response, calls = await generate_with_fixture(monkeypatch, status=402)
    assert response.status_code == 502
    assert response.json()["outcome"] == "credits_exhausted"
    assert "credits" in response.json()["message"]
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_overall_deadline_cancels_provider_work(monkeypatch):
    response, calls = await generate_with_fixture(monkeypatch, deadline=0.01, delay=0.1)
    assert response.status_code == 504
    assert response.json()["outcome"] == "timeout"
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload", [{"count": 7}, {"difficulty": "expert"}, {"topic": "x"}]
)
async def test_invalid_requests_make_zero_provider_requests(monkeypatch, payload):
    response, calls = await generate_with_fixture(monkeypatch, payload=payload)
    assert response.status_code == 422
    assert calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize("gap", ["\n[...]\n", "\n\n...\n\n", "\n…\n"])
async def test_separated_excerpts_are_never_one_continuous_quote(monkeypatch, gap):
    def mutate(body, result):
        if "plugins" in body:
            citation = result["choices"][0]["message"]["annotations"][0]["url_citation"]
            citation["content"] = (
                f"First retained passage about comparable sales.{gap}Separate retained passage about comparable sales."
            )
        elif body["response_format"]["json_schema"]["name"] == "candidate":
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            data["questions"][0]["citations"][0]["quote"] = (
                f"First retained passage about comparable sales.{gap}Separate retained passage about comparable sales."
            )
            message["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["outcome"] == "invalid_candidate"
    assert len(calls) == 3


@pytest.mark.asyncio
async def test_missing_server_access_code_fails_closed(monkeypatch):
    monkeypatch.delenv("DEMO_ACCESS_CODE", raising=False)
    app = create_app(
        transport=httpx.MockTransport(
            lambda request: (_ for _ in ()).throw(
                AssertionError("Must not call provider")
            )
        )
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "anything"}
        )
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "published_date,expected",
    [("2020-05-01", "2020-05-01"), ("2099-01-01", None), ("not a date", None)],
)
async def test_publication_metadata_is_not_retrieval_time(
    monkeypatch, published_date, expected
):
    def mutate(body, result):
        if "plugins" in body:
            result["choices"][0]["message"]["annotations"][0]["url_citation"][
                "published_date"
            ] = published_date

    response, _ = await generate_with_fixture(monkeypatch, mutate)
    source = response.json()["quiz"]["sources"][0]
    assert source["publication_date"] == expected
    assert source["retrieved_at"].endswith("Z")


@pytest.mark.asyncio
async def test_source_and_passage_references_are_stable_across_attempts(monkeypatch):
    first, _ = await generate_with_fixture(monkeypatch)
    second, _ = await generate_with_fixture(monkeypatch)
    a, b = first.json()["quiz"]["sources"][0], second.json()["quiz"]["sources"][0]
    assert a["id"] == b["id"]
    assert a["passages"][0]["id"] == b["passages"][0]["id"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "data",
    [
        None,
        [],
        {"choices": []},
        {"choices": [None]},
        {"choices": [{"finish_reason": "stop", "message": None}]},
    ],
)
async def test_malformed_provider_response_returns_failure_without_a_quiz(
    monkeypatch, data
):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    calls = []

    async def provider(request):
        calls.append(request)
        return httpx.Response(200, content=json.dumps(data).encode())

    app = create_app(transport=httpx.MockTransport(provider))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "fixture-code"}
        )
    assert response.status_code == 502
    assert response.json()["outcome"] == "provider_failure"
    assert "quiz" not in response.json()
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("separator", ["\n", "\r\n", "\t", "\u00a0"])
async def test_quote_line_wrapping_preserves_the_original_evidence(
    monkeypatch, separator
):
    def mutate(body, result):
        if "plugins" in body:
            citation = result["choices"][0]["message"]["annotations"][0]["url_citation"]
            citation["content"] = citation["content"].replace(
                "sold similar", f"sold{separator}similar"
            )

    response, _ = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 200, response.json().get("message")
    quiz = response.json()["quiz"]
    text = quiz["sources"][0]["passages"][0]["text"]
    quote = quiz["questions"][0]["citations"][0]["quote"]
    assert f"sold{separator}similar" in text
    assert quote == text


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "quote",
    [
        "Comparable sales use old similar properties to estimate value.",
        "Comparable sales use recently sold similar properties to estimate value!",
        "Comparable sales use recently soldsimilar properties to estimate value.",
    ],
)
async def test_quote_words_punctuation_and_word_boundaries_cannot_be_rewritten(
    monkeypatch, quote
):
    def mutate(body, result):
        if (
            "plugins" not in body
            and body["response_format"]["json_schema"]["name"] == "candidate"
        ):
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            data["questions"][0]["citations"][0]["quote"] = quote
            message["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["outcome"] == "invalid_candidate"
    assert response.json()["validation_check"] == "question_schema"
    assert "quiz" not in response.json()
    assert len(calls) == 3


@pytest.mark.asyncio
async def test_provider_cannot_supply_a_padded_quote(
    monkeypatch,
):
    def mutate(body, result):
        if (
            "plugins" not in body
            and body["response_format"]["json_schema"]["name"] == "candidate"
        ):
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            data["questions"][0]["citations"][0]["quote"] = "sales             use"
            message["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 422
    assert response.json()["validation_check"] == "question_schema"
    assert "quiz" not in response.json()
    assert len(calls) == 3
