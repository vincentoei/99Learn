"""Recorded production failure: replay is free and must remain fail-closed."""

import json
import time
from datetime import datetime, timezone, date
from pathlib import Path

import httpx
import pytest

from models import GenerationRequest, Source
from pipeline import generate_quiz, reporting_end
from provider import OpenRouter, PipelineFailure

TRACE = json.loads(
    (Path(__file__).parent / "data/current-ten-rejected.json").read_text()
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fixture,outcome,reason",
    [
        ("current-ten-rejected.json", "evidence_shortfall", "source_context"),
        ("current-ten-follow-up-rejected.json", "call_limit", "insufficient_questions"),
    ],
)
async def test_recorded_current_ten_remains_withheld(
    monkeypatch, fixture, outcome, reason
):
    trace = json.loads((Path(__file__).parent / "data" / fixture).read_text())

    class FixedClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 4, 12, tzinfo=timezone.utc)

    monkeypatch.setattr("pipeline.datetime", FixedClock)
    calls = []

    async def respond(request):
        assert request.method == "POST"  # verified Sources replay without fetching
        body = json.loads(request.content)
        calls.append(body)
        assert len(calls) <= 4
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": trace["responses"][len(calls) - 1]["message"],
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    sources = [Source.model_validate_json(json.dumps(s)) for s in trace["sources"]]
    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        provider = OpenRouter(client, "fixture-only", "fixture-model")
        with pytest.raises(PipelineFailure) as failure:
            await generate_quiz(
                provider,
                time.monotonic(),
                180,
                GenerationRequest(**trace["request"]),
                sources,
                date(2026, 12, 4),
            )
    assert failure.value.outcome == outcome
    assert failure.value.evidence_reason == reason
    assert len(calls) == 4
    # The policy must reach retrieval, generation and independent review alike.
    for call in calls[1:]:
        assert "MARKET EVIDENCE REQUIREMENTS" in call["messages"][0]["content"]


def test_actual_reporting_period_is_supported_and_recent():
    assert reporting_end("3rd Quarter 2026") == date(2026, 9, 30)
    assert (date(2026, 12, 4) - reporting_end("3rd Quarter 2026")).days == 65


def test_recorded_reviewer_approval_does_not_override_source_policy():
    from copy import deepcopy
    from models import Review, TopicContext
    from pipeline import approved, suitable_context, validate_candidate

    review = Review.model_validate_json(TRACE["responses"][3]["message"]["content"])
    sources = [Source.model_validate_json(json.dumps(s)) for s in TRACE["sources"]]
    passages = {p.id: (s.id, p.text) for s in sources for p in s.passages}
    candidate = validate_candidate(
        TRACE["responses"][2]["message"]["content"], passages, 10
    )
    context = TopicContext(
        topic=TRACE["request"]["topic"],
        geography="Singapore",
        temporal_scope="current",
        location_dependent=True,
        in_domain=True,
        requested_period=None,
        refinement="",
    )
    assert approved(review, "easy")
    assert not suitable_context(review, candidate, sources, context)
    # Independently isolate the URA failure: the reporting period and authority
    # qualify, but Singapore is absent from BOTH cited excerpts (and raw search).
    ura = sources[1]
    assert all("singapore" not in p.text.lower() for p in ura.passages)
    # Isolate context validation, not a publishable two-Question Quiz.
    subset = candidate.model_copy(update={"questions": candidate.questions[-2:]})
    ura_review = deepcopy(review)
    ura_review.sources = [review.sources[1]]
    assert ura_review.sources[0].authority == "government"
    assert not suitable_context(ura_review, subset, sources, context)
    industry = review.sources[0]
    assert industry.authority == "industry"
    assert industry.segment is industry.metric is industry.reporting_period is None
