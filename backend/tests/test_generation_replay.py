"""Replay returned evidence and generated Questions at the public API boundary."""

import json
from pathlib import Path

import httpx
import pytest

from main import create_app
from tests.fixtures import completion, review


@pytest.mark.asyncio
async def test_real_returned_passages_and_questions_produce_a_complete_quiz(
    monkeypatch,
):
    monkeypatch.setenv("DEMO_ACCESS_CODE", "fixture-code")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fixture-key")
    trace = json.loads(
        (Path(__file__).parent / "data/returned-passages.json").read_text()
    )
    responses = [*trace["responses"], completion(json.dumps(review()))]
    # Preserve real research and Question content, adapting the historical
    # generation envelope to the passage-selection protocol. Review is synthetic.
    message = responses[1]["choices"][0]["message"]
    generated = json.loads(message["content"])
    for question in generated["questions"]:
        question["citations"] = [
            {"passage_id": citation["passage_id"]} for citation in question["citations"]
        ]
    message["content"] = json.dumps(generated)
    calls = []

    async def provider(request):
        calls.append(json.loads(request.content))
        if len(calls) == 3:
            evidence = json.loads(request.content)["messages"][1]["content"]
            return httpx.Response(
                200, json=completion(json.dumps(review(json.loads(evidence))))
            )
        return httpx.Response(200, json=responses[len(calls) - 1])

    app = create_app(transport=httpx.MockTransport(provider))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/quizzes", json={}, headers={"X-Demo-Code": "fixture-code"}
        )
    assert response.status_code == 200, response.json().get("message")
    assert len(response.json()["quiz"]["questions"]) == 5
    assert len(calls) == 3
