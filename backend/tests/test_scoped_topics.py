"""Synthetic OpenRouter fixtures: these are not live retrieval findings."""

import json

import pytest

from tests.fixtures import completion
from tests.test_generation import generate_with_fixture


def scoped_fixture(body, result):
    stage = body.get("response_format", {}).get("json_schema", {}).get("name")
    if stage == "scope":
        result.clear()
        result.update(
            completion(
                json.dumps(
                    {
                        "in_domain": True,
                        "location_dependent": False,
                        "geography": None,
                        "temporal_scope": "timeless",
                        "requested_period": None,
                    }
                )
            )
        )


@pytest.mark.asyncio
async def test_free_text_and_medium_context_survive_to_quiz(monkeypatch):
    response, _ = await generate_with_fixture(
        monkeypatch,
        scoped_fixture,
        payload={
            "topic": "Property valuation principles",
            "difficulty": "medium",
            "count": 5,
        },
    )
    assert response.status_code == 200, response.text
    quiz = response.json()["quiz"]
    assert quiz["topic"] == "Property valuation principles"
    assert quiz["difficulty"] == "medium"
    assert quiz["count"] == 5
    assert quiz["context"]["temporal_scope"] == "timeless"


@pytest.mark.asyncio
async def test_ten_questions_are_never_silently_shortened(monkeypatch):
    response, _ = await generate_with_fixture(monkeypatch, payload={"count": 10})
    assert response.status_code == 422
    assert response.json()["outcome"] == "offer_five"
    assert "quiz" not in response.json()
    token = response.json()["offer_token"]
    accepted, calls = await generate_with_fixture(
        monkeypatch,
        payload={
            "count": 10,
            "accept_five_token": token,
        },
    )
    assert accepted.status_code == 200, accepted.text
    assert len(accepted.json()["quiz"]["questions"]) == 5
    assert accepted.json()["quiz"]["count"] == 5
    assert accepted.json()["quiz"]["requested_count"] == 10
    assert calls == []


@pytest.mark.asyncio
async def test_wrong_difficulty_is_withheld_even_when_other_checks_pass(monkeypatch):
    def mutate(body, result):
        scoped_fixture(body, result)
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            message = result["choices"][0]["message"]
            review = json.loads(message["content"])
            review["questions"][0]["matches_difficulty"] = False
            message["content"] = json.dumps(review)

    response, _ = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Property valuation principles",
            "difficulty": "hard",
        },
    )
    assert response.status_code == 422
    assert response.json()["outcome"] == "call_limit"
    assert "quiz" not in response.json()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "published,period,expected",
    [
        ("2026-09-05", "Q3 2026", "success"),  # inclusive cutoff at fixed Dec 4
        ("2026-09-04", "Q3 2026", "evidence_shortfall"),
        (None, "Q3 2026", "evidence_shortfall"),
        ("2026-12-05", "Q3 2026", "evidence_shortfall"),
        ("2026-12-01", "Q1 2020", "evidence_shortfall"),
        ("2026-12-01", "Q1 2027", "evidence_shortfall"),
        ("2026-12-01", None, "evidence_shortfall"),
    ],
)
async def test_current_market_requires_recent_publication_and_reporting_period(
    monkeypatch,
    published,
    period,
    expected,
):
    from datetime import datetime, timezone

    class FixedClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 4, 12, tzinfo=timezone.utc)

    monkeypatch.setattr("pipeline.datetime", FixedClock)

    def mutate(body, result):
        scoped_fixture(body, result)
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
                citation = annotation["url_citation"]
                citation["published_date"] = published
                citation["content"] += (
                    f" Singapore residential price index Reporting period: {period or 'unknown'}."
                )
        elif stage == "review":
            review = json.loads(message["content"])
            for source in review.get("sources", []):
                source.update(
                    authority="government",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period=period,
                )
            message["content"] = json.dumps(review)

    response, _ = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Current Singapore residential prices",
        },
    )
    assert response.json()["outcome"] == expected, response.text
    if expected == "success":
        source = response.json()["quiz"]["sources"][0]
        assert source["publication_date"] == "2026-09-05"
        assert source["context"]["reporting_period"] == "Q3 2026"
    else:
        assert "quiz" not in response.json()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "geography,outcome",
    [
        (None, "clarification"),
        ("Singapore", "success"),
        ("Guessed country", "clarification"),
    ],
)
async def test_location_requires_explicit_input_and_can_resume(
    monkeypatch, geography, outcome
):
    def mutate(body, result):
        scoped_fixture(body, result)
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "scope"
        ):
            result["choices"][0]["message"]["content"] = json.dumps(
                {
                    "in_domain": True,
                    "location_dependent": True,
                    "geography": geography,
                    "temporal_scope": "timeless",
                    "requested_period": None,
                }
            )

    response, calls = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Property ownership rules",
            "geography": "Singapore" if geography == "Singapore" else "",
        },
    )
    assert response.json()["outcome"] == outcome
    if outcome == "clarification":
        assert len(calls) == 1
        assert "quiz" not in response.json()
    else:
        assert response.json()["quiz"]["context"]["geography"] == "Singapore"


@pytest.mark.asyncio
async def test_out_of_domain_stops_before_research(monkeypatch):
    def mutate(body, result):
        scoped_fixture(body, result)
        data = json.loads(result["choices"][0]["message"]["content"])
        data["in_domain"] = False
        result["choices"][0]["message"]["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(
        monkeypatch, mutate, payload={"topic": "Baking bread"}
    )
    assert response.json()["outcome"] == "out_of_domain"
    assert "property" in response.json()["message"]
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("count", [0, 4, 6, 9, 11, "5", True])
async def test_unsupported_counts_start_no_provider_work(monkeypatch, count):
    response, calls = await generate_with_fixture(monkeypatch, payload={"count": count})
    assert response.status_code == 422
    assert calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize("difficulty", ["easy", "medium", "hard"])
async def test_difficulty_and_scope_reach_all_stages(monkeypatch, difficulty):
    response, calls = await generate_with_fixture(
        monkeypatch,
        scoped_fixture,
        payload={
            "topic": "Property valuation principles",
            "difficulty": difficulty,
        },
    )
    assert response.status_code == 200
    assert response.json()["quiz"]["difficulty"] == difficulty
    for call in calls:
        data = json.loads(call["messages"][1]["content"])
        assert data["difficulty"] == difficulty
        if "context" in data:
            assert data["context"]["topic"] == "Property valuation principles"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "check",
    [
        "supported",
        "single_answer",
        "matches_context",
        "scope_consistent",
        "suitable_source",
    ],
)
async def test_hard_questions_do_not_bypass_other_review_gates(monkeypatch, check):
    def mutate(body, result):
        scoped_fixture(body, result)
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            message = result["choices"][0]["message"]
            review = json.loads(message["content"])
            review["questions"][0][check] = False
            message["content"] = json.dumps(review)

    response, calls = await generate_with_fixture(
        monkeypatch, mutate, payload={"difficulty": "hard"}
    )
    assert response.json()["outcome"] == "invalid_candidate"
    assert "quiz" not in response.json()
    assert len(calls) <= 5


@pytest.mark.asyncio
@pytest.mark.parametrize("supported_count", [0, 4, 6, 9])
async def test_partial_candidates_never_publish_or_offer_five(
    monkeypatch, supported_count
):
    def mutate(body, result):
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "candidate"
        ):
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            data["questions"] = (data["questions"] * 2)[:supported_count]
            message["content"] = json.dumps(data)

    response, _ = await generate_with_fixture(
        monkeypatch, mutate, payload={"count": 10}
    )
    assert response.status_code == 422
    assert response.json()["outcome"] != "offer_five"
    assert "quiz" not in response.json()


@pytest.mark.asyncio
async def test_five_offer_rejects_changed_inputs_tampering_and_expiry(monkeypatch):
    response, _ = await generate_with_fixture(monkeypatch, payload={"count": 10})
    token = response.json()["offer_token"]
    for payload in [
        {"count": 10, "difficulty": "hard", "accept_five_token": token},
        {"count": 10, "accept_five_token": token + "tampered"},
    ]:
        rejected, calls = await generate_with_fixture(monkeypatch, payload=payload)
        assert rejected.status_code == 422
        assert "quiz" not in rejected.json()
        assert calls == []
    import time

    now = time.time()
    monkeypatch.setattr("offers.time.time", lambda: now + 601)
    rejected, calls = await generate_with_fixture(
        monkeypatch, payload={"count": 10, "accept_five_token": token}
    )
    assert rejected.status_code == 422
    assert calls == []


@pytest.mark.asyncio
async def test_ten_complete_questions_publish_with_ten_reviews(monkeypatch):
    from tests.fixtures import FACTS, research, candidate

    facts = FACTS + [
        (
            "Income",
            "The income approach relates property value to the income a property can generate.",
        ),
        (
            "Cost",
            "The cost approach considers the cost of replacing a property after allowing for depreciation.",
        ),
        (
            "Inspection",
            "An inspection records the physical characteristics and condition of a property.",
        ),
        (
            "Purpose",
            "The purpose of a valuation helps define the basis on which value is assessed.",
        ),
        (
            "Date",
            "A valuation represents an estimate of value at a particular valuation date.",
        ),
    ]

    def mutate(body, result):
        if "plugins" in body:
            result.clear()
            result.update(research(facts))
        elif (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "candidate"
        ):
            evidence = json.loads(body["messages"][1]["content"])
            result["choices"][0]["message"]["content"] = json.dumps(
                candidate(evidence, facts)
            )

    response, _ = await generate_with_fixture(
        monkeypatch, mutate, payload={"count": 10}
    )
    assert response.status_code == 200, response.json().get("message")
    quiz = response.json()["quiz"]
    assert quiz["count"] == quiz["requested_count"] == len(quiz["questions"]) == 10


@pytest.mark.asyncio
async def test_historical_request_uses_requested_period_with_honest_unknown_publication(
    monkeypatch,
):
    def mutate(body, result):
        scoped_fixture(body, result)
        message = result["choices"][0]["message"]
        stage = body.get("response_format", {}).get("json_schema", {}).get("name")
        if stage == "scope":
            message["content"] = json.dumps(
                {
                    "in_domain": True,
                    "location_dependent": True,
                    "geography": "Singapore",
                    "temporal_scope": "historical",
                    "requested_period": "Q1 2020",
                }
            )
        elif "plugins" in body:
            for annotation in message["annotations"]:
                annotation["url_citation"]["content"] += (
                    " Singapore residential price index in Q1 2020."
                )
        elif stage == "review":
            data = json.loads(message["content"])
            for source in data["sources"]:
                source.update(
                    authority="statistics",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period="Q1 2020",
                )
            message["content"] = json.dumps(data)

    response, _ = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Singapore housing prices",
            "period": "Q1 2020",
        },
    )
    assert response.status_code == 200, response.json().get("message")
    quiz = response.json()["quiz"]
    assert quiz["context"]["requested_period"] == "Q1 2020"
    assert quiz["context"]["temporal_scope"] == "historical"
    assert quiz["sources"][0]["publication_date"] is None
    assert quiz["sources"][0]["context"]["reporting_period"] == "Q1 2020"


@pytest.mark.asyncio
async def test_five_questions_must_pass_review_before_an_offer(monkeypatch):
    def mutate(body, result):
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            message = result["choices"][0]["message"]
            data = json.loads(message["content"])
            data["questions"][0]["supported"] = False
            message["content"] = json.dumps(data)

    response, _ = await generate_with_fixture(
        monkeypatch, mutate, payload={"count": 10}
    )
    assert response.json()["outcome"] == "invalid_candidate"
    assert "offer_token" not in response.json()
    assert "quiz" not in response.json()


@pytest.mark.asyncio
async def test_conflicting_metric_scopes_are_withheld(monkeypatch):
    def mutate(body, result):
        scoped_fixture(body, result)
        stage = body.get("response_format", {}).get("json_schema", {}).get("name")
        message = result["choices"][0]["message"]
        if stage == "scope":
            message["content"] = json.dumps(
                {
                    "in_domain": True,
                    "location_dependent": True,
                    "geography": "Singapore",
                    "temporal_scope": "historical",
                    "requested_period": "Q1 2020",
                }
            )
        elif "plugins" in body:
            for i, annotation in enumerate(message["annotations"]):
                metric = "median price" if i == 0 else "price index"
                annotation["url_citation"]["content"] += (
                    f" Singapore residential {metric} rose 5% in Q1 2020."
                )
        elif stage == "review":
            data = json.loads(message["content"])
            for source in data["sources"]:
                source.update(
                    authority="statistics",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period="Q1 2020",
                )
            data["questions"][0]["scope_consistent"] = False
            message["content"] = json.dumps(data)

    response, _ = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Singapore property prices in Q1 2020",
        },
    )
    assert response.json()["outcome"] == "call_limit"
    assert "quiz" not in response.json()


@pytest.mark.asyncio
async def test_a_recent_period_elsewhere_in_source_cannot_freshen_an_old_citation(
    monkeypatch,
):
    def mutate(body, result):
        scoped_fixture(body, result)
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
                source = annotation["url_citation"]
                source["published_date"] = "2026-12-01"
                source["content"] += (
                    " Singapore residential price index in Q1 2020.\n[...]\nSingapore residential price index in Q3 2026."
                )
        elif stage == "review":
            data = json.loads(message["content"])
            for source in data["sources"]:
                source.update(
                    authority="government",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period="Q3 2026",
                )
            message["content"] = json.dumps(data)

    response, _ = await generate_with_fixture(
        monkeypatch, mutate, payload={"topic": "Current Singapore residential prices"}
    )
    assert response.json()["outcome"] == "evidence_shortfall"
    assert "quiz" not in response.json()


@pytest.mark.asyncio
@pytest.mark.parametrize("period", ["", "Q1 2020"])
async def test_explicit_fields_survive_a_classifier_omission(monkeypatch, period):
    def mutate(body, result):
        scoped_fixture(
            body, result
        )  # Deliberately returns null geography and timeless.
        message = result["choices"][0]["message"]
        if "plugins" in body:
            for annotation in message["annotations"]:
                annotation["url_citation"]["content"] += (
                    " Singapore residential price index in Q1 2020."
                )
        elif (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            data = json.loads(message["content"])
            for source in data["sources"]:
                source.update(
                    authority="statistics",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period="Q1 2020",
                )
            message["content"] = json.dumps(data)

    response, _ = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Property prices",
            "geography": "Singapore",
            "period": period,
        },
    )
    if period:
        assert response.json()["outcome"] == "clarification"
        assert response.json()["clarification_field"] == "period"
        return
    assert response.status_code == 200, response.json().get("message")
    context = response.json()["quiz"]["context"]
    assert context["geography"] == "Singapore"


@pytest.mark.asyncio
async def test_missing_historical_period_identifies_the_clarification_field(
    monkeypatch,
):
    def mutate(body, result):
        scoped_fixture(body, result)
        data = json.loads(result["choices"][0]["message"]["content"])
        data.update(
            temporal_scope="historical", location_dependent=True, geography="Singapore"
        )
        result["choices"][0]["message"]["content"] = json.dumps(data)

    response, calls = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={"topic": "Historical property valuation", "geography": "Singapore"},
    )
    assert response.json()["outcome"] == "clarification"
    assert response.json()["clarification_field"] == "period"
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "period", ["latest available", "current period", "last 90 days"]
)
async def test_current_period_phrases_keep_the_publication_date_gate(
    monkeypatch, period
):
    def mutate(body, result):
        scoped_fixture(body, result)
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "scope"
        ):
            result["choices"][0]["message"]["content"] = json.dumps(
                {
                    "in_domain": True,
                    "location_dependent": True,
                    "geography": "Singapore",
                    "temporal_scope": "current",
                    "requested_period": None,
                }
            )

    # Undated fixture Sources must be rejected immediately after research.
    response, calls = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Singapore property prices",
            "geography": "Singapore",
            "period": period,
        },
    )
    assert response.json()["outcome"] == "evidence_shortfall"
    research_context = json.loads(calls[1]["messages"][1]["content"])["context"]
    assert research_context["temporal_scope"] == "current"
    assert len(calls) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "difficulty,reasoning_type",
    [("medium", "identify"), ("hard", "interpret"), ("easy", "apply")],
)
async def test_reasoning_type_must_match_even_when_review_claims_a_match(
    monkeypatch, difficulty, reasoning_type
):
    def mutate(body, result):
        if (
            body.get("response_format", {}).get("json_schema", {}).get("name")
            == "review"
        ):
            message = result["choices"][0]["message"]
            review = json.loads(message["content"])
            for question in review["questions"]:
                question["matches_difficulty"] = True
                question["reasoning_type"] = reasoning_type
                question["reasoning_requirement"] = {
                    "identify": "The Learner identifies a fact stated directly in the passage.",
                    "interpret": "The Learner compares supported information to derive a conclusion.",
                    "apply": "The Learner applies the supported principle to a scenario decision.",
                }[reasoning_type]
            message["content"] = json.dumps(review)

    response, _ = await generate_with_fixture(
        monkeypatch, mutate, payload={"difficulty": difficulty}
    )
    assert response.status_code == 422
    assert response.json()["outcome"] == "invalid_candidate"
    assert response.json()["validation_check"] == "review_rejected"
    assert "quiz" not in response.json()
