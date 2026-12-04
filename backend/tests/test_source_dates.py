"""Synthetic source-date regressions; no network or paid provider calls."""

import json
from datetime import date, datetime, timezone
from unittest.mock import AsyncMock

import httpx
from pydantic import HttpUrl

from models import Source
from source_dates import (
    fetch_document,
    page_date,
    parse_date,
    passage_date,
    public_addresses,
)

import pytest

from tests.test_generation import generate_with_fixture


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "source_html",
    [
        None,
        '<meta property="article:published_time" content="2026-10-23T10:00:00+08:00">',
    ],
)
async def test_current_market_accepts_explicit_publication_in_returned_passage(
    monkeypatch, source_html
):
    class FixedClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 4, 12, tzinfo=timezone.utc)

    monkeypatch.setattr("pipeline.datetime", FixedClock)

    def mutate(body, result):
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
                annotation["url_citation"]["content"] += (
                    "\nPublished: 23 October 2026\n" if source_html is None else "\n"
                ) + "Singapore residential price index Reporting period: Q3 2026."
        elif stage == "review":
            review = json.loads(message["content"])
            for source in review["sources"]:
                source.update(
                    authority="government",
                    geography="Singapore",
                    segment="residential",
                    metric="price index",
                    reporting_period="Q3 2026",
                )
            message["content"] = json.dumps(review)

    response, calls = await generate_with_fixture(
        monkeypatch,
        mutate,
        payload={
            "topic": "Current Singapore private residential prices",
            "geography": "Singapore",
            "count": 5,
            "difficulty": "easy",
        },
        source_html=source_html,
    )
    assert response.json()["outcome"] == "success", response.text
    source = response.json()["quiz"]["sources"][0]
    assert source["publication_date"] == "2026-10-23"
    assert source["publication_date_evidence"]["kind"] == (
        "page_metadata" if source_html else "passage"
    )
    assert (
        "23 October 2026" in source["publication_date_evidence"]["value"]
        if source_html is None
        else "2026-10-23" in source["publication_date_evidence"]["value"]
    )
    assert len(calls) == 4


TODAY = date(2026, 12, 4)


def source(text="Singapore residential prices for Q3 2026."):
    return Source.model_validate_json(
        json.dumps(
            {
                "id": "s-test",
                "url": "https://example.org/report",
                "title": "Market report",
                "retrieved_at": "2026-12-04T12:00:00Z",
                "publication_date": None,
                "passages": [{"id": "p-test", "text": text}],
            }
        )
    )


@pytest.mark.parametrize(
    "value,expected",
    [
        ("2026-10-23T02:08:33.000Z", date(2026, 10, 23)),
        ("2026-10-23", date(2026, 10, 23)),
        ("23 Oct 2026", date(2026, 10, 23)),
        ("October 23, 2026", date(2026, 10, 23)),
        ("2026-12-05", None),
        ("2026-02-30", None),
        ("2026", None),
    ],
)
def test_supported_publication_formats(value, expected):
    assert parse_date(value, TODAY) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Last updated: 23 October 2026",
        "Retrieved: 23 October 2026",
        "The reporting period ends 23 October 2026.",
        "Published: 5 December 2026",
        "October 2026 residential prices",
        "Published: 23 October 2026\nPublished: 24 October 2026",
    ],
)
def test_uncertain_or_nonpublication_passage_dates_stay_unknown(text):
    assert passage_date(source(text), TODAY) is None


@pytest.mark.parametrize(
    "html,expected",
    [
        ('<meta property="article:modified_time" content="2026-10-23">', None),
        ('<meta property="article:published_time" content="2026-12-05">', None),
        (
            '<meta property="article:published_time" content="2026-10-23"><meta itemprop="datePublished" content="2026-10-24">',
            None,
        ),
        (
            '<script type="application/ld+json">{"@type":"Article","url":"https://other.example/report","datePublished":"2026-10-23"}</script>',
            None,
        ),
        (
            '<script type="application/ld+json">{"@type":"Article","dateModified":"2026-10-23"}</script>',
            None,
        ),
        (
            '<script type="application/ld+json">{"@graph":[{"@type":"NewsArticle","url":"https://example.org/report","datePublished":"2026-10-23"}]}</script>',
            date(2026, 10, 23),
        ),
    ],
)
def test_page_metadata_is_publication_for_the_actual_article(html, expected):
    result = page_date(html, source(), TODAY)
    assert (result[0] if result else None) == expected


@pytest.mark.asyncio
async def test_fetch_pins_public_ip_preserves_tls_hostname_and_drops_cookies(
    monkeypatch,
):
    monkeypatch.setattr(
        "source_dates.public_addresses", AsyncMock(return_value=["93.184.216.34"])
    )

    async def respond(request):
        assert request.url.host == "93.184.216.34"
        assert request.headers["host"] == "example.org"
        assert request.extensions["sni_hostname"] == "example.org"
        assert not request.headers.get("cookie")
        assert "authorization" not in request.headers
        return httpx.Response(
            200,
            text='<meta itemprop="datePublished" content="2026-10-23">',
            headers={"content-type": "text/html"},
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        assert await fetch_document(client, source())


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,headers,body",
    [
        (
            302,
            {"location": "https://127.0.0.1/", "content-type": "text/html"},
            "redirect",
        ),
        (200, {"content-type": "application/pdf"}, "pdf"),
        (200, {"content-type": "text/html"}, "x" * 512001),
    ],
)
async def test_unusable_pages_are_bounded_and_never_follow_redirects(
    monkeypatch, status, headers, body
):
    monkeypatch.setattr(
        "source_dates.public_addresses", AsyncMock(return_value=["93.184.216.34"])
    )
    requests = []

    async def respond(request):
        requests.append(request)
        return httpx.Response(status, headers=headers, text=body)

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        assert await fetch_document(client, source()) is None
    assert len(requests) == 1


@pytest.mark.asyncio
async def test_dns_with_any_private_answer_is_rejected(monkeypatch):
    import asyncio

    lookup = AsyncMock(
        return_value=[
            (2, 1, 6, "", ("93.184.216.34", 443)),
            (2, 1, 6, "", ("127.0.0.1", 443)),
        ]
    )
    monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", lookup)
    assert await public_addresses("example.org", 443) == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "url",
    [
        "http://example.org/report",
        "https://user:password@example.org/report",
        "https://example.org:8443/report",
    ],
)
async def test_unsafe_urls_make_no_request(monkeypatch, url):
    entry = source().model_copy(update={"url": HttpUrl(url)})
    lookup = AsyncMock(side_effect=AssertionError("No DNS should run"))
    monkeypatch.setattr("source_dates.public_addresses", lookup)
    async with httpx.AsyncClient() as client:
        assert await fetch_document(client, entry) is None
    lookup.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("period", ["", "latest", "Q1", "12345"])
async def test_historical_mode_requires_fixed_year_before_any_paid_work(
    monkeypatch, period
):
    response, calls = await generate_with_fixture(
        monkeypatch,
        payload={
            "topic": "Singapore private residential price index",
            "temporal_scope": "historical",
            "period": period,
        },
    )
    assert response.json()["outcome"] == "clarification"
    assert response.json()["clarification_field"] == "period"
    assert calls == []


@pytest.mark.asyncio
async def test_conflicting_explicit_mode_stops_before_search(monkeypatch):
    response, calls = await generate_with_fixture(
        monkeypatch,
        payload={
            "topic": "Property valuation principles",
            "temporal_scope": "current",
            "geography": "Singapore",
        },
    )
    assert response.json()["outcome"] == "clarification"
    assert response.json()["clarification_field"] == "temporal_scope"
    assert len(calls) == 1


@pytest.mark.parametrize(
    "html,expected",
    [
        (
            '<h1>URA release</h1></div><p class="prose-label-sm-medium">1 October 2026</p><p>Future releases in 2027</p>',
            date(2026, 10, 1),
        ),
        ("<h1>A different release</h1><p>1 October 2026</p>", None),
        ("<h1>URA release</h1><p>5 December 2026</p>", None),
        ("<h1>URA release</h1><p>Old figures</p><p>1 October 2026</p>", None),
    ],
)
def test_ura_release_header_requires_matching_title_and_its_own_date(html, expected):
    entry = source().model_copy(
        update={
            "title": "URA release | URA",
            "url": HttpUrl("https://www.ura.gov.sg/news/media/pr26-69/"),
        }
    )
    result = page_date(html, entry, TODAY)
    assert (result[0] if result else None) == expected
    if result:
        assert result[1].kind == "page_header"
        assert result[1].value == "URA release\n1 October 2026"
    assert page_date(html, source(), TODAY) is None


def test_live_publication_label_with_slash_and_time():
    result = passage_date(
        source("Published/ 30 Nov 2026 16:34\nMarket reporting period: October 2026"),
        TODAY,
    )
    assert result and result[0] == date(2026, 11, 30)


def test_webpage_publication_matches_source_and_ignores_nested_correction_dates():
    html = '<script type="application/ld+json">{"@graph":[{"@type":"WebPage","@id":"https://example.org/report#webpage","datePublished":"2026-11-10","dateModified":"2026-12-03","correction":{"datePublished":"2026-11-30"}}]}</script>'
    result = page_date(html, source(), TODAY)
    assert result and result[0] == date(2026, 11, 10)


@pytest.mark.parametrize("period", ["3rd Quarter 2026", "3Q2026", "Q3 2026", "Q32026"])
def test_real_quarter_formats_keep_the_same_reporting_period_end(period):
    from pipeline import reporting_end

    assert reporting_end(period) == date(2026, 9, 30)


@pytest.mark.asyncio
async def test_current_mode_with_fixed_period_stops_before_paid_work(monkeypatch):
    response, calls = await generate_with_fixture(
        monkeypatch,
        payload={
            "topic": "Current Singapore prices",
            "temporal_scope": "current",
            "period": "Q1 2020",
        },
    )
    assert response.json()["clarification_field"] == "temporal_scope"
    assert calls == []
