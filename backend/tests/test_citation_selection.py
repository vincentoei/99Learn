"""Public API regression for model-authored quotations diverging from evidence."""

import json
from pathlib import Path

import httpx
import pytest

from main import create_app
from tests.fixtures import fixture_provider


@pytest.mark.asyncio
async def test_supported_question_uses_retained_passage_without_model_quote_copying(
    monkeypatch,
):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    capture = json.loads(
        (Path(__file__).parent / "data/quote-paraphrase.json").read_text()
    )
    calls = []

    def mutate(body, result):
        if "plugins" in body:
            result["choices"][0]["message"]["annotations"][0]["url_citation"][
                "content"
            ] = capture["passage"]
        elif body["response_format"]["json_schema"]["name"] == "candidate":
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            question = data["questions"][0]
            question["text"] = (
                "What should comparable sales share with the subject property?"
            )
            question["choices"][0]["text"] = (
                "Similar physical and legal characteristics"
            )
            question["explanation"] = (
                "The retained passage requires similar physical and legal characteristics."
            )
            if "quote" in question["citations"][0]:
                question["citations"][0]["quote"] = capture["quote"]
            message["content"] = json.dumps(data)

    async def provider(request):
        calls.append(json.loads(request.content))
        return httpx.Response(200, json=fixture_provider(request, mutate))

    app = create_app(transport=httpx.MockTransport(provider))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "fixture-code"}
        )
    assert response.status_code == 200, response.text
    quiz = response.json()["quiz"]
    assert quiz["questions"][0]["citations"][0]["quote"] == capture["passage"]
    assert '"quote"' not in json.dumps(
        calls[1]["response_format"]["json_schema"]["schema"]
    )
    assert len(calls) == 3


@pytest.mark.asyncio
@pytest.mark.parametrize("gap", ["\n[...]\n", "\n\n...\n\n", "\n…\n"])
async def test_selected_passage_never_includes_an_excerpt_gap(monkeypatch, gap):
    from tests.test_generation import generate_with_fixture

    first = "First retained passage about comparable sales."
    second = "Separate retained passage about comparable sales."

    def mutate(body, result):
        if "plugins" in body:
            result["choices"][0]["message"]["annotations"][0]["url_citation"][
                "content"
            ] = first + gap + second

    response, calls = await generate_with_fixture(monkeypatch, mutate)
    assert response.status_code == 200, response.text
    quiz = response.json()["quiz"]
    assert [p["text"] for p in quiz["sources"][0]["passages"]] == [first, second]
    assert quiz["questions"][0]["citations"][0]["quote"] == first
    schema = calls[1]["response_format"]["json_schema"]["schema"]
    allowed = schema["$defs"]["PassageSelection"]["properties"]["passage_id"]["enum"]
    assert set(allowed) == {
        p["id"] for source in quiz["sources"] for p in source["passages"]
    }
    reviewed = json.loads(calls[2]["messages"][1]["content"])
    assert reviewed["questions"][0]["citations"][0]["quote"] == first
