"""Wikimedia Pageviews REST API: official, free, no key. Used as a public, auditable demand proxy
(how many people read about a product type each month). It is a proxy, not sales data, and is labelled so.
Docs: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html
"""
from __future__ import annotations

import datetime as dt
import urllib.parse

import httpx

from .http import USER_AGENT

API = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{article}/monthly/{start}/{end}"


def url_for(article: str, months: int = 36, today: dt.date | None = None) -> str:
    today = today or dt.date.today()
    end = today.replace(day=1) - dt.timedelta(days=1)                 # last complete month
    start_year, start_month = end.year, end.month - months + 1
    while start_month <= 0:
        start_month += 12
        start_year -= 1
    return API.format(article=urllib.parse.quote(article.replace(" ", "_"), safe=""),
                      start=f"{start_year}{start_month:02d}0100", end=end.strftime("%Y%m%d00"))


def parse(payload: dict) -> list[tuple[str, float]]:
    out = []
    for item in payload.get("items", []):
        ts = str(item["timestamp"])
        out.append((f"{ts[0:4]}-{ts[4:6]}", float(item["views"])))
    return sorted(out)


def fetch_monthly(article: str, months: int = 36, transport=None) -> tuple[str, list[tuple[str, float]]]:
    url = url_for(article, months)
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20, transport=transport) as c:
        r = c.get(url)
    if r.status_code == 404:
        return url, []
    r.raise_for_status()
    return url, parse(r.json())
