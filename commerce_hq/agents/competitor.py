"""Agent 06 Competitor Intelligence.

Workflows:
  observe_page        fetch one public competitor product page (robots.txt honoured, rate limited) and record the
                      schema.org Product data the site publishes (title, price, currency, availability).
  record_observation  record an observation made by a person or another tool, with its URL.
  summarize           price range and observed-competitor count for an opportunity (historical database).
Never copies branding, images or text; stores only factual price/availability data points.
"""
from __future__ import annotations

import statistics
import urllib.parse

from .. import db
from ..connectors import http
from .base import AgentSpec, Context, TaskInputError

SPEC = AgentSpec(
    id="competitor", number=6, name="Competitor Intelligence", reports_to="master",
    mission="Build a historical, factual picture of competitor offers and prices.",
    responsibilities=["Record competitor product prices and availability from public pages",
                      "Track price changes over time", "Count observed competitors (saturation signal)",
                      "Summarize price ranges for the Finance and Decision agents"],
    permissions=["read_public_web", "write_internal"],
    kpis=["observations recorded", "price changes detected", "fetches blocked by robots.txt (should be respected, not bypassed)"],
    limits=["Honours robots.txt and rate limits", "Stores facts only: no copied text, images or branding",
            "Observed competitor count is a sample, never presented as market total"],
)


def _competitor_id(conn, url: str, name: str | None = None) -> int:
    domain = urllib.parse.urlparse(url).netloc.lower().removeprefix("www.")
    if not domain:
        raise TaskInputError("url must include a domain")
    conn.execute("INSERT OR IGNORE INTO competitors(domain,name,first_seen) VALUES (?,?,?)", (domain, name, db.utcnow()))
    return db.one(conn, "SELECT id FROM competitors WHERE domain=?", (domain,))["id"]


def _record(ctx, url, title, price, currency, availability, method, opp_id=None, shipping_note=None) -> dict:
    cid = _competitor_id(ctx.conn, url)
    prev = db.one(ctx.conn, "SELECT price FROM competitor_observations WHERE url=? AND price IS NOT NULL ORDER BY id DESC LIMIT 1", (url,))
    ctx.conn.execute(
        "INSERT INTO competitor_observations(competitor_id,opportunity_id,url,product_title,price,currency,availability,"
        "shipping_note,method,observed_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (cid, opp_id, url, title, price, currency, availability, shipping_note, method, db.utcnow()))
    change = None
    if prev and price is not None and prev["price"] != price:
        change = {"from": prev["price"], "to": price}
        ctx.log("competitor_price_change", f"{url}: {prev['price']} -> {price}")
    return {"competitor_id": cid, "price": price, "price_change": change}


def observe_page(ctx: Context) -> dict:
    ctx.require("url")
    ctx.guard("read_public_web")
    try:
        r = http.polite_get(ctx.payload["url"])
    except http.FetchBlocked as e:
        ctx.log("fetch_blocked", str(e), level="warning")
        raise TaskInputError(str(e))           # do not retry a page we are not allowed to read
    products = http.extract_products(r.text)
    if not products:
        ctx.log("no_structured_product_data", ctx.payload["url"])
        return {"recorded": 0, "note": "page publishes no schema.org Product data; record manually if needed"}
    p = products[0]
    res = _record(ctx, ctx.payload["url"], p["title"], p["price"], p["currency"], p["availability"], "jsonld_fetch",
                  ctx.payload.get("opportunity_id"))
    ctx.log("competitor_observed", f"{ctx.payload['url']} price={p['price']} {p['currency']}")
    return {"recorded": 1, **res}


def record_observation(ctx: Context) -> dict:
    ctx.require("url", "price")
    p = ctx.payload
    res = _record(ctx, p["url"], p.get("product_title"), float(p["price"]), p.get("currency", "USD"),
                  p.get("availability"), "manual_entry", p.get("opportunity_id"), p.get("shipping_note"))
    ctx.log("competitor_observed", f"{p['url']} price={p['price']} (manual)")
    return res


def summary_for(conn, opp_id: int) -> dict:
    obs = db.rows(conn, "SELECT competitor_id, price FROM competitor_observations WHERE opportunity_id=? AND price IS NOT NULL", (opp_id,))
    prices = [o["price"] for o in obs]
    return {"observed_competitors": len({o["competitor_id"] for o in obs}), "observations": len(obs),
            "price_min": min(prices) if prices else None, "price_median": statistics.median(prices) if prices else None,
            "price_max": max(prices) if prices else None}


def summarize(ctx: Context) -> dict:
    ctx.require("opportunity_id")
    return summary_for(ctx.conn, int(ctx.payload["opportunity_id"]))


SPEC.handlers = {"observe_page": observe_page, "record_observation": record_observation, "summarize": summarize}
SPEC.inputs = {"observe_page": ["url"], "record_observation": ["url", "price"], "summarize": ["opportunity_id"]}
