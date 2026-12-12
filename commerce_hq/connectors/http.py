"""Compliant HTTP fetching for public pages: robots.txt is honoured, requests are rate limited per host,
responses are size-capped, and everything fetched is untrusted data."""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.robotparser

import httpx

USER_AGENT = "CommerceAIHQ-Research/0.1 (+research bot; respects robots.txt)"
MAX_BYTES = 2_000_000
MIN_INTERVAL_S = 5.0
_last_hit: dict[str, float] = {}
_robots: dict[str, urllib.robotparser.RobotFileParser] = {}


class FetchBlocked(Exception):
    pass


def _client(transport=None) -> httpx.Client:
    return httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True, transport=transport)


def robots_allows(url: str, transport=None) -> bool:
    p = urllib.parse.urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    rp = _robots.get(base)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        try:
            with _client(transport) as c:
                r = c.get(base + "/robots.txt")
            if r.status_code in (401, 403):
                rp.disallow_all = True
            elif r.status_code >= 400:
                rp.allow_all = True
            else:
                rp.parse(r.text.splitlines())
        except httpx.HTTPError:
            rp.disallow_all = True          # cannot verify permission -> do not fetch
        _robots[base] = rp
    return rp.can_fetch(USER_AGENT, url)


def polite_get(url: str, transport=None) -> httpx.Response:
    if not url.startswith("https://"):
        raise FetchBlocked("only https URLs are fetched")
    if not robots_allows(url, transport):
        raise FetchBlocked(f"robots.txt disallows {url}")
    host = urllib.parse.urlparse(url).netloc
    wait = MIN_INTERVAL_S - (time.monotonic() - _last_hit.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    with _client(transport) as c:
        r = c.get(url)
    _last_hit[host] = time.monotonic()
    if len(r.content) > MAX_BYTES:
        raise FetchBlocked("response too large")
    return r


_JSONLD = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)


def extract_products(html: str) -> list[dict]:
    """Read schema.org Product offers that the site itself publishes for search engines (structured, public)."""
    found = []

    def walk(node):
        if isinstance(node, list):
            for n in node:
                walk(n)
        elif isinstance(node, dict):
            t = node.get("@type")
            types = t if isinstance(t, list) else [t]
            if "Product" in types:
                offers = node.get("offers") or {}
                if isinstance(offers, list):
                    offers = offers[0] if offers else {}
                price = offers.get("price") or offers.get("lowPrice")
                try:
                    price = float(price) if price is not None else None
                except (TypeError, ValueError):
                    price = None
                avail = str(offers.get("availability") or "").rsplit("/", 1)[-1] or None
                found.append({"title": str(node.get("name") or "")[:300], "price": price,
                              "currency": offers.get("priceCurrency"), "availability": avail})
            for v in node.values():
                if isinstance(v, (list, dict)):
                    walk(v)

    for block in _JSONLD.findall(html):
        try:
            walk(json.loads(block.strip()))
        except ValueError:
            continue
    return found
