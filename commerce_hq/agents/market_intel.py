"""Agent 03 Market Intelligence (with Agent 04 Emerging Trends logic).

Workflows:
  scan_demand      for each active watchlist topic, pull monthly Wikipedia pageviews (official API), store signals,
                   compute trend metrics, and hand strong topics to Product Discovery.
  import_signals   record externally researched series (e.g. Google Trends exports) with their source URL.
  add_topic        add a topic to the watchlist.
"""
from __future__ import annotations

import datetime as dt
import time

from .. import db, trends
from ..connectors import wikimedia
from .base import AgentSpec, Context, TaskInputError

SPEC = AgentSpec(
    id="market_intel", number=3, name="Global Market Intelligence", reports_to="master",
    mission="Find shifts in consumer demand early, from real public sources only.",
    responsibilities=["Monitor demand for watchlist topics across categories", "Detect emerging and seasonal demand",
                      "Separate short spikes from sustained growth", "Hand strong topics to Product Discovery"],
    permissions=["read_public_web", "write_internal"],
    kpis=["topics scanned per cycle", "share of scans with usable data", "emerging topics later validated by QA"],
    limits=["Never fabricates or extrapolates missing data", "Uses only official/public APIs, honours robots.txt",
            "Pageviews are a demand proxy, never reported as sales"],
)

EMERGING_THRESHOLD = 60


def _store_series(ctx: Context, topic: str, source: str, metric: str, series, url: str, simulated=False) -> int:
    n = 0
    for period, value in series:
        ctx.conn.execute(
            "INSERT INTO signals(topic,source,metric,period,value,source_url,fetched_at,simulated) VALUES (?,?,?,?,?,?,?,?) "
            "ON CONFLICT(topic,source,metric,period) DO UPDATE SET value=excluded.value, fetched_at=excluded.fetched_at",
            (topic, source, metric, period, value, url, db.utcnow(), int(simulated)))
        n += 1
    return n


def _analyze_topic(ctx: Context, topic: str, source: str) -> dict:
    series = [(r["period"], r["value"]) for r in db.rows(
        ctx.conn, "SELECT period, value FROM signals WHERE topic=? AND source=? ORDER BY period", (topic, source))]
    res = trends.analyze(series)
    ctx.conn.execute(
        "INSERT INTO trend_scores(topic,source,computed_at,months,trend_score,confidence,metrics,classification) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (topic, source, db.utcnow(), res["months"], res.get("trend_score"), res["confidence"], db.jdump(res),
         res["classification"]))
    return res


def scan_demand(ctx: Context) -> dict:
    ctx.guard("read_public_web")
    # Pageviews are monthly: a topic needs one fetch per month. Fetch only stale topics, a few per run, oldest first.
    stale_days = int(ctx.payload.get("stale_days", 20))
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=stale_days)).isoformat()
    topics = db.rows(ctx.conn, """SELECT w.*, (SELECT MAX(fetched_at) FROM signals s WHERE s.topic=w.topic AND s.source='wikimedia_pageviews') last
                                  FROM watchlist w WHERE w.active=1 AND w.wiki_article IS NOT NULL ORDER BY last IS NOT NULL, last, w.id""")
    topics = [t for t in topics if not t["last"] or t["last"] < cutoff]
    limit = int(ctx.payload.get("limit") or 8)
    out = {"scanned": 0, "no_data": [], "errors": [], "emerging": [], "stale_remaining": max(0, len(topics) - limit), "rate_limited": False}
    spacing = float(ctx.payload.get("spacing_s", 3.0))     # be polite to the free API
    for i, t in enumerate(topics[:limit]):
        if i and spacing:
            time.sleep(spacing)
        try:
            url, series = wikimedia.fetch_monthly(t["wiki_article"], 36)
        except wikimedia.RateLimited as e:
            out["rate_limited"] = True
            out["errors"].append(f"{t['topic']}: {e}")
            break
        except Exception as e:  # noqa: BLE001 - one bad topic must not stop the scan
            out["errors"].append(f"{t['topic']}: {type(e).__name__}: {e}"[:200])
            continue
        if not series:
            out["no_data"].append(t["topic"])
            continue
        _store_series(ctx, t["topic"], "wikimedia_pageviews", "monthly_pageviews", series, url)
        res = _analyze_topic(ctx, t["topic"], "wikimedia_pageviews")
        out["scanned"] += 1
        if (res.get("trend_score") or 0) >= EMERGING_THRESHOLD and res["classification"] in ("emerging", "sustained_growth"):
            out["emerging"].append({"topic": t["topic"], "score": res["trend_score"], "class": res["classification"]})
            ctx.delegate("product_discovery", "discover_from_trend",
                         {"topic": t["topic"], "category": t["category"], "source": "wikimedia_pageviews"},
                         key=f"discover:{t['topic']}:{db.utcnow()[:7]}")
    if out["errors"] and not out["scanned"] and not out["rate_limited"]:
        raise RuntimeError("all topics failed: " + "; ".join(out["errors"][:3]))
    ctx.log("demand_scan", f"{out['scanned']} topics scanned, {len(out['emerging'])} emerging, "
                           f"{len(out['errors'])} errors, {len(out['no_data'])} without data"
                           f"{', stopped: rate limited' if out['rate_limited'] else ''}, {out['stale_remaining']} topics left for later runs")
    return out


def import_signals(ctx: Context) -> dict:
    ctx.require("topic", "source", "metric", "source_url", "series")
    series = ctx.payload["series"]
    if not isinstance(series, list) or not all(isinstance(p, (list, tuple)) and len(p) == 2 for p in series):
        raise TaskInputError("series must be a list of [YYYY-MM, value]")
    if not str(ctx.payload["source_url"]).startswith("http"):
        raise TaskInputError("source_url must be a real link to where the data came from")
    n = _store_series(ctx, ctx.payload["topic"], ctx.payload["source"], ctx.payload["metric"], series,
                      ctx.payload["source_url"])
    res = _analyze_topic(ctx, ctx.payload["topic"], ctx.payload["source"])
    ctx.log("signals_imported", f"{n} points for {ctx.payload['topic']} from {ctx.payload['source']}")
    return {"points": n, "trend": res}


def add_topic(ctx: Context) -> dict:
    ctx.require("topic", "category")
    ctx.conn.execute("INSERT OR IGNORE INTO watchlist(topic,category,wiki_article,added_by,added_at) VALUES (?,?,?,?,?)",
                     (ctx.payload["topic"], ctx.payload["category"], ctx.payload.get("wiki_article"),
                      ctx.task.get("created_by", "unknown"), db.utcnow()))
    ctx.log("watchlist_topic_added", ctx.payload["topic"])
    return {"added": ctx.payload["topic"]}


SPEC.handlers = {"scan_demand": scan_demand, "import_signals": import_signals, "add_topic": add_topic}
SPEC.inputs = {"scan_demand": [], "import_signals": ["topic", "source", "metric", "source_url", "series"],
               "add_topic": ["topic", "category"]}
