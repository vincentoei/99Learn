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


def research():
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
            for i, (title, text) in enumerate(FACTS)
        ],
    )


def candidate(evidence):
    sources = evidence["sources"]
    return {
        "questions": [
            {
                "id": f"q{i + 1}",
                "text": f"According to the Source, what is true about {title.lower()}?",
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
                        "source_id": sources[i]["id"],
                        "passage_id": sources[i]["passages"][0]["id"],
                        "quote": text,
                    }
                ],
            }
            for i, (title, text) in enumerate(FACTS)
        ]
    }


def review():
    return {
        "approved": True,
        "questions": [
            {
                "question_id": f"q{i + 1}",
                "supported": True,
                "single_answer": True,
                "distinct_learning_point": True,
                "easy_english": True,
                "suitable_source": True,
            }
            for i in range(5)
        ],
    }


def fixture_provider(request, mutate=None):
    body = json.loads(request.content)
    if "plugins" in body:
        result = research()
    elif body["response_format"]["json_schema"]["name"] == "candidate":
        evidence = json.loads(body["messages"][1]["content"])
        result = completion(json.dumps(candidate(evidence)))
    else:
        result = completion(json.dumps(review()))
    if mutate:
        mutate(body, result)
    return result
