"""Public API regression coverage for bounded recovery and diagnosis."""

import json

import pytest

from tests.test_generation import generate_with_fixture
from models import DEFAULT_TOPIC


async def test_conceptual_period_requests_clarification_before_research(monkeypatch):
    response, calls = await generate_with_fixture(
        monkeypatch,
        payload={
            "topic": DEFAULT_TOPIC,
            "count": 10,
            "geography": "Singapore",
            "period": "2021",
        },
    )
    assert response.json()["outcome"] == "clarification"
    assert response.json()["clarification_field"] == "period"
    assert len(calls) == 1


async def test_incomplete_review_retains_safe_diagnostics(monkeypatch):
    def mutate(body, result):
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            result["choices"][0]["finish_reason"] = "length"
            result["usage"]["completion_tokens_details"] = {"reasoning_tokens": 5990}

    response, _ = await generate_with_fixture(monkeypatch, mutate)
    data = response.json()
    assert data["outcome"] == "incomplete_output"
    assert "review" in data["message"].lower()
    record = data["metadata"]["calls"][-1]
    assert record["finish_reason"] == "length"
    assert record["usage"]["reasoning_tokens"] == 5990


@pytest.mark.parametrize(
    "second_review", ["pass", "reject", "bad_source", "incomplete"]
)
async def test_five_passing_questions_are_reviewed_again_before_offer(
    monkeypatch, second_review
):
    reviews = 0

    def mutate(body, result):
        nonlocal reviews
        stage = body.get("response_format", {}).get("json_schema", {}).get("name")
        message = result["choices"][0]["message"]
        if stage == "candidate":
            data = json.loads(message["content"])
            for i, q in enumerate(data["questions"].copy()):
                extra = {
                    **q,
                    "id": f"q{i + 6}",
                    "text": f"Unsupported learning point {i + 6}?",
                }
                data["questions"].append(extra)
            message["content"] = json.dumps(data)
        if stage == "review":
            reviews += 1
            data = json.loads(message["content"])
            if reviews == 1:
                data["approved"] = False
                for q in data["questions"][:5]:
                    q["supported"] = False
            else:
                assert len(json.loads(body["messages"][1]["content"])["questions"]) == 5
                if second_review == "reject":
                    data["questions"][0]["distinct_learning_point"] = False
                elif second_review == "bad_source":
                    data["sources"][0]["authority"] = "other"
                elif second_review == "incomplete":
                    result["choices"][0]["finish_reason"] = "length"
            message["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": DEFAULT_TOPIC,
            "count": 10,
            "geography": "Singapore",
        },
    )
    expected = {
        "pass": "offer_five",
        "reject": "call_limit",
        "bad_source": "evidence_shortfall",
        "incomplete": "incomplete_output",
    }
    assert response.json()["outcome"] == expected[second_review]
    if second_review != "pass":
        assert "offer_token" not in response.json()
        assert "quiz" not in response.json()
    assert reviews == 2
    assert len(calls) == 5
    assert calls[2]["max_tokens"] == 10000
    assert calls[3]["max_tokens"] == 9000
    assert calls[4]["max_tokens"] == 6000
    if second_review == "pass":
        accepted, paid = await generate_with_fixture(
            monkeypatch,
            payload={
                "topic": DEFAULT_TOPIC,
                "count": 10,
                "geography": "Singapore",
                "accept_five_token": response.json()["offer_token"],
            },
        )
        assert accepted.status_code == 200
        quiz = accepted.json()["quiz"]
        assert quiz["requested_count"] == 10 and quiz["count"] == 5
        assert [q["id"] for q in quiz["questions"]] == [f"q{i + 1}" for i in range(5)]
        assert all("learning point" in q["text"] for q in quiz["questions"])
        assert paid == []


async def test_quality_rejection_distinguishes_exhausted_recovery(monkeypatch):
    def mutate(body, result):
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            data = json.loads(result["choices"][0]["message"]["content"])
            data["questions"][0]["plausible_distractors"] = False
            result["choices"][0]["message"]["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(
        monkeypatch, mutate, payload={"geography": "Singapore"}
    )
    assert response.json()["outcome"] == "call_limit"
    assert response.json()["validation_check"] == "review_rejected"
    assert "distractors" in response.json()["message"]
    assert len(calls) == 4
