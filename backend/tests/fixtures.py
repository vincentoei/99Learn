"""Synthetic provider-boundary data, never a saved live Quiz."""

import json

FACTS = [
    (
        "Comparable sales",
        "Comparable sales use recently sold similar properties to estimate value.",
    ),
    (
        "Location",
        "Location affects property value because access to transport and amenities matters.",
    ),
    (
        "Condition",
        "Property condition affects value; repairs may reduce what a buyer will pay.",
    ),
    (
        "Adjustments",
        "Adjustments account for differences between a property and comparable sales.",
    ),
    (
        "Price and value",
        "An asking price is a seller's request and is not necessarily market value.",
    ),
]


def completion(content, annotations=None):
    return {
        "id": "fixture-id",
        "model": "openai/gpt-5.4-mini",
        "usage": {"prompt_tokens": 100, "completion_tokens": 200, "cost": 0.001},
        "choices": [
            {
                "finish_reason": "stop",
                "message": {"content": content, "annotations": annotations or []},
            }
        ],
    }


def research(facts=FACTS):
    return completion(
        "This prose is NOT evidence.",
        [
            {
                "type": "url_citation",
                "url_citation": {
                    "url": f"https://example.org/valuation/{i}",
                    "title": title,
                    "content": text,
                },
            }
            for i, (title, text) in enumerate(facts)
        ],
    )


def candidate(evidence, facts=FACTS):
    sources = evidence["sources"]
    return {
        "questions": [
            {
                "id": f"q{i + 1}",
                "text": (
                    [
                        "A valuer must choose evidence for a home. Which principle should guide the use of comparable sales?",
                        "Two homes are otherwise similar, but one has better transport access. Which principle should guide the valuation?",
                        "A buyer finds that a home needs repairs. Which principle should guide their view of its value?",
                        "A comparable sale differs from the subject home. Which principle should guide the valuation?",
                        "A seller lists a home above an estimated market value. Which principle should guide a buyer's interpretation?",
                    ][i]
                    if evidence.get("difficulty") == "hard" and i < 5
                    else f"According to the Source, what is true about {title.lower()}?"
                ),
                "choices": [
                    {"id": "A", "text": text},
                    {"id": "B", "text": "It always sets the final sale price."},
                    {"id": "C", "text": "It is irrelevant to every valuation."},
                    {"id": "D", "text": "It replaces all professional judgement."},
                ],
                "correct_choice_id": "A",
                "explanation": text,
                "citations": [
                    {
                        "passage_id": sources[i]["passages"][0]["id"],
                    }
                ],
            }
            for i, (title, text) in enumerate(facts)
        ]
    }


def review(evidence=None):
    return {
        "approved": True,
        "sources": [
            {
                "source_id": source["id"],
                "publisher": "Synthetic industry publisher",
                "authority": "industry",
                "suitability_note": "Synthetic fixture, not authority evidence.",
                "geography": None,
                "segment": None,
                "metric": None,
                "reporting_period": None,
            }
            for source in (evidence or {}).get("sources", [])
        ],
        "questions": [
            {
                "question_id": f"q{i + 1}",
                "supported": True,
                "single_answer": True,
                "plausible_distractors": True,
                "distinct_learning_point": True,
                "easy_english": True,
                "suitable_source": True,
                "reasoning_type": {
                    "easy": "identify",
                    "medium": "interpret",
                    "hard": "apply",
                }[(evidence or {}).get("difficulty", "easy")],
                "reasoning_requirement": "Controlled review fixture for the requested reasoning operation.",
                "matches_difficulty": True,
                "matches_context": True,
                "scope_consistent": True,
            }
            for i in range(len((evidence or {}).get("questions", [None] * 5)))
        ],
    }


def fixture_provider(request, mutate=None):
    body = json.loads(request.content)
    if "plugins" in body:
        result = research()
    elif body["response_format"]["json_schema"]["name"] == "candidate":
        evidence = json.loads(body["messages"][1]["content"])
        result = completion(json.dumps(candidate(evidence)))
    elif body["response_format"]["json_schema"]["name"] == "scope":
        result = completion(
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
    else:
        result = completion(
            json.dumps(review(json.loads(body["messages"][1]["content"])))
        )
    if mutate:
        mutate(body, result)
    return result
