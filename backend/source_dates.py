"""Verify publication dates without model inference or extra paid calls.

Only explicit publication labels/metadata count. Updated/retrieved dates, URL
years and dates mentioned in an article never establish publication.
"""

import asyncio
import ipaddress
import json
import re
import socket
import time
from datetime import date, datetime
from html.parser import HTMLParser
from typing import Any

import httpx

from models import PublicationDateEvidence, Source

MAX_PAGE_BYTES = 512_000
MAX_FETCH_SECONDS = 5
MAX_DATE_SECONDS = 7


def parse_date(value: str, today: date) -> date | None:
    value = value.strip()
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00")).date()
        except ValueError:
            parsed = None
            for pattern in ("%d %B %Y", "%d %b %Y", "%B %d, %Y", "%b %d, %Y"):
                try:
                    parsed = datetime.strptime(value, pattern).date()
                    break
                except ValueError:
                    pass
    return parsed if parsed and parsed <= today else None


def passage_date(
    source: Source, today: date
) -> tuple[date, PublicationDateEvidence] | None:
    found: list[tuple[date, str]] = []
    for passage in source.passages:
        for match in re.finditer(
            r"(?im)^\s*(?:published(?:\s+on)?|publication\s+date|date\s+of\s+publication|"
            r"release\s+date|date\s+of\s+release|issued(?:\s+on)?)\s*[:/]?\s*"
            r"(\d{4}-\d{2}-\d{2}(?:T[^\s<]+)?|\d{1,2}\s+[A-Za-z]+\s+\d{4}|"
            r"[A-Za-z]+\s+\d{1,2},\s+\d{4})(?:\s+\d{1,2}:\d{2})?\s*$",
            passage.text,
        ):
            parsed = parse_date(match[1], today)
            if parsed:
                found.append((parsed, match[0].strip()))
    if len({item[0] for item in found}) != 1:
        return None
    parsed, value = found[0]
    return parsed, PublicationDateEvidence(
        kind="passage", value=value, source_url=source.url
    )


class PublicationMetadata(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.values: list[str] = []
        self.documents: list[Any] = []
        self.json_script = False
        self.script_parts: list[str] = []
        self.in_heading = False
        self.heading_parts: list[str] = []
        self.heading = ""
        self.after_heading = False
        self.in_header_date = False
        self.header_date_parts: list[str] = []
        self.header_date = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "h1":
            self.in_heading = True
        elif tag == "p" and self.after_heading and not self.header_date:
            self.in_header_date = True
        elif tag in ("h2", "h3", "article"):
            self.after_heading = False
        if tag == "meta":
            key = (
                attributes.get("property")
                or attributes.get("name")
                or attributes.get("itemprop")
                or ""
            ).lower()
            if key in {
                "article:published_time",
                "datepublished",
                "publication_date",
                "dc.date.issued",
                "dcterms.issued",
            }:
                content = attributes.get("content")
                if content:
                    self.values.append(content)
        if tag == "script" and attributes.get("type", "") == "application/ld+json":
            self.json_script = True
            self.script_parts = []

    def handle_data(self, data: str) -> None:
        if self.json_script:
            self.script_parts.append(data)
        if self.in_heading:
            self.heading_parts.append(data)
        if self.in_header_date:
            self.header_date_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "h1":
            self.in_heading = False
            self.heading = " ".join("".join(self.heading_parts).split())
            self.after_heading = True
        if tag == "p" and self.in_header_date:
            self.in_header_date = False
            self.after_heading = False
            self.header_date = " ".join("".join(self.header_date_parts).split())
        if tag == "script" and self.json_script:
            self.json_script = False
            try:
                self.documents.append(json.loads("".join(self.script_parts)))
            except (ValueError, RecursionError):
                pass


def page_date(
    html: str, source: Source, today: date
) -> tuple[date, PublicationDateEvidence] | None:
    parser = PublicationMetadata()
    try:
        parser.feed(html)
    except (ValueError, RecursionError):
        return None
    for document in parser.documents:
        nodes = document if isinstance(document, list) else [document]
        for node in nodes:
            if isinstance(node, dict) and isinstance(node.get("@graph"), list):
                nodes = [*nodes, *node["@graph"]]
        for node in nodes:
            if not isinstance(node, dict):
                continue
            types = node.get("@type", [])
            if isinstance(types, str):
                types = [types]
            if not isinstance(types, list) or not any(
                t
                in (
                    "Article",
                    "NewsArticle",
                    "Report",
                    "ScholarlyArticle",
                    "BlogPosting",
                    "WebPage",
                    "Dataset",
                )
                for t in types
            ):
                continue
            identity = (
                node.get("mainEntityOfPage") or node.get("url") or node.get("@id")
            )
            if isinstance(identity, dict):
                identity = identity.get("@id")
            if not identity and any(t in ("WebPage", "Dataset") for t in types):
                continue
            if identity and (
                not isinstance(identity, str)
                or identity.split("#")[0].rstrip("/") != str(source.url).rstrip("/")
            ):
                continue
            if isinstance(node.get("datePublished"), str):
                parser.values.append(node["datePublished"])
    found = [(parse_date(value, today), value) for value in parser.values]
    valid = [(parsed, value) for parsed, value in found if parsed]
    if (
        not parser.values
        and source.url.host == "www.ura.gov.sg"
        and source.url.path
        and source.url.path.startswith("/news/media/")
    ):
        # URA labels its release date immediately below the matching H1. Its
        # JSON-LD exposes dateModified only, which is deliberately not used.
        title = source.title.split("|")[0].strip()
        published = parse_date(parser.header_date, today)
        if published and parser.heading.casefold() == title.casefold():
            return published, PublicationDateEvidence(
                kind="page_header",
                value=f"{parser.heading}\n{parser.header_date}"[:500],
                source_url=source.url,
            )
    if len({item[0] for item in valid}) != 1:
        return None
    parsed, value = valid[0]
    return parsed, PublicationDateEvidence(
        kind="page_metadata",
        value=f"datePublished: {value}"[:500],
        source_url=source.url,
    )


async def public_addresses(host: str, port: int) -> list[str]:
    # Resolve once, reject any private answer, and connect to this exact IP.
    records = await asyncio.get_running_loop().getaddrinfo(
        host, port, type=socket.SOCK_STREAM
    )
    addresses = list(dict.fromkeys(str(record[4][0]) for record in records))
    if not addresses or any(
        not ipaddress.ip_address(address).is_global for address in addresses
    ):
        return []
    return addresses


async def fetch_document(client: httpx.AsyncClient, source: Source) -> str | None:
    url = httpx.URL(str(source.url))
    # No credentials, custom ports, redirects or cookies from other sites.
    if (
        url.scheme != "https"
        or url.port not in (None, 443)
        or url.username
        or url.password
    ):
        return None
    addresses = await public_addresses(url.host, 443)
    if not addresses:
        return None
    async with client.stream(
        "GET",
        url.copy_with(host=addresses[0]),
        headers={
            "Host": url.host,
            "Accept": "text/html",
            "Cookie": "",
            "Connection": "close",
        },
        extensions={"sni_hostname": url.host},
        follow_redirects=False,
        timeout=MAX_FETCH_SECONDS,
    ) as response:
        if response.status_code != 200 or "text/html" not in response.headers.get(
            "content-type", ""
        ):
            return None
        chunks = bytearray()
        async for chunk in response.aiter_bytes():
            chunks.extend(chunk)
            if len(chunks) > MAX_PAGE_BYTES:
                return None
        return chunks.decode("utf-8", errors="replace")


async def resolve_publication_dates(
    sources: list[Source], client: httpx.AsyncClient, today: date, expires_at: float
) -> None:
    async def resolve(source: Source) -> None:
        if source.publication_date is not None:
            return
        try:
            async with asyncio.timeout(MAX_FETCH_SECONDS):
                html = await fetch_document(client, source)
            result = page_date(html, source, today) if html else None
            if result:
                source.publication_date, source.publication_date_evidence = result
        except (httpx.HTTPError, OSError, ValueError, TimeoutError):
            # Inaccessible/undated Sources remain unknown; no search retries.
            return

    remaining = min(MAX_DATE_SECONDS, expires_at - time.monotonic())
    if remaining <= 0:
        return
    try:
        async with asyncio.timeout(remaining):
            await asyncio.gather(*(resolve(source) for source in sources[:5]))
    except TimeoutError:
        pass
