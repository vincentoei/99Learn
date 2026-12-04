"""Saved playback uses real retained content and never the paid provider."""

import json
from pathlib import Path

import httpx
import pytest

from main import create_app

EXAMPLE_PATH = Path(__file__).parents[1] / "examples/valuation-fundamentals.json"


@pytest.mark.asyncio
@pytest.mark.parametrize("configured", [False, True])
async def test_public_example_preserves_real_quiz_without_provider_work(
    monkeypatch, configured
):
    for name in ("OPENROUTER_API_KEY", "DEMO_ACCESS_CODE"):
        if configured:
            monkeypatch.setenv(name, "must-not-leak")
        else:
            monkeypatch.delenv(name, raising=False)
    calls = []

    async def provider(request):
        calls.append(request)
        return httpx.Response(402, json={"error": {"message": "No credits"}})

    app = create_app(transport=httpx.MockTransport(provider))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/api/examples/valuation-fundamentals")
    assert response.status_code == 200, response.text
    example = response.json()
    original = json.loads(
        (
            Path(__file__).parents[2]
            / "docs/evidence/issue-4-hosted-after-review-fix.json"
        ).read_text()
    )["scenarios"][2]["attempts"][0]["response"]["quiz"]
    assert example["quiz"] == original
    assert example["id"] == "valuation-fundamentals"
    assert example["record_url"].endswith("issue-4-hosted-after-review-fix.json")
    assert "must-not-leak" not in response.text
    assert "example.org" not in response.text
    assert calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fault",
    [
        "missing_field",
        "missing_difficulty",
        "wrong_count",
        "wrong_requested_count",
        "duplicate_question",
        "duplicate_wording",
        "duplicate_choice",
        "invalid_answer",
        "unknown_source",
        "unknown_passage",
        "changed_quote",
        "duplicate_source",
        "duplicate_passage",
        "wrong_source_context",
        "invalid_json",
        "missing_file",
        "credential_field",
    ],
)
async def test_malformed_saved_examples_fail_visibly_without_provider_work(
    monkeypatch, fault
):
    saved = json.loads(EXAMPLE_PATH.read_text())
    quiz = saved["quiz"]
    question = quiz["questions"][0]
    if fault == "missing_field":
        del quiz["metadata"]
    elif fault == "missing_difficulty":
        del quiz["difficulty"]
    elif fault == "wrong_count":
        quiz["count"] = 10
    elif fault == "wrong_requested_count":
        quiz["count"] = 10
        quiz["questions"] *= 2
    elif fault == "duplicate_question":
        quiz["questions"][1]["id"] = question["id"]
    elif fault == "duplicate_wording":
        quiz["questions"][1]["text"] = question["text"]
    elif fault == "duplicate_choice":
        question["choices"][1] = question["choices"][0]
    elif fault == "invalid_answer":
        question["correct_choice_id"] = "Z"
    elif fault == "unknown_source":
        question["citations"][0]["source_id"] = "missing"
    elif fault == "unknown_passage":
        question["citations"][0]["passage_id"] = "missing"
    elif fault == "changed_quote":
        question["citations"][0]["quote"] = "An invented supporting quotation."
    elif fault == "duplicate_source":
        quiz["sources"].append(quiz["sources"][0])
    elif fault == "duplicate_passage":
        quiz["sources"][1]["passages"].append(quiz["sources"][0]["passages"][0])
    elif fault == "wrong_source_context":
        quiz["sources"][0]["context"]["source_id"] = "missing"
    elif fault == "credential_field":
        saved["demo_code"] = "must-not-leak"

    # The retained file is an input boundary; do not patch application internals.
    original_read = Path.read_text

    def read(path, *args, **kwargs):
        if path == EXAMPLE_PATH:
            if fault == "missing_file":
                raise FileNotFoundError(path)
            return "{" if fault == "invalid_json" else json.dumps(saved)
        return original_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read)
    calls = []

    async def provider(request):
        calls.append(request)
        raise AssertionError("Saved examples must never reach OpenRouter")

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(
            app=create_app(transport=httpx.MockTransport(provider))
        ),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/examples/valuation-fundamentals")
    assert response.status_code == 503, response.text[:200]
    assert response.json()["outcome"] == "example_unavailable"
    assert "failed validation" in response.json()["message"]
    assert "quiz" not in response.json()
    assert "must-not-leak" not in response.text
    assert calls == []
