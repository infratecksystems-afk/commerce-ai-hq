"""Business intelligence report: real figures only, and every missing figure says it is missing and why.

Inputs
  store_orders            synced orders (shift capture). Test orders (Shopify `test`) and simulated rows are excluded.
  product_costs           per-SKU cost basis (verified | estimate) for contribution estimates.
  a metrics capture       optional JSON written by a shift from the Shopify connector's ShopifyQL answers
                          (the queries are in METRICS_QUERIES below), shaped
                          {"fetched_at": ISO time, "period": "last 7 days", "results": {name: {"columns": [...], "rows": [...]}}}

Each metric is {"value", "status", "source", "note"} where status is one of
  verified      read from Shopify (orders or ShopifyQL) for the stated period
  estimate      computed from verified inputs plus estimated costs
  unavailable   we cannot see it yet; `note` says what would make it available
  not_applicable  the activity does not exist (e.g. ad spend while no ads run)
Nothing is ever filled with a guess.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import db, store_state

# Run each through the Shopify connector's graphql_query as  { shopifyqlQuery(query: "<text>") { parseErrors tableData { columns { name } rows } } }
METRICS_QUERIES = {
    "sessions": "FROM sessions SHOW sessions, conversion_rate SINCE -6d UNTIL today",
    "sessions_by_referrer": "FROM sessions SHOW sessions GROUP BY referrer_source SINCE -6d UNTIL today",
    "sales": "FROM sales SHOW orders, total_sales, net_sales SINCE -6d UNTIL today",
}

# Tracking we rely on, what proves it works, and what we know today. Updated by hand when verified.
TRACKING = [
    {"event": "Shopify sessions and conversion (built-in analytics)", "status": "verified",
     "evidence": "ShopifyQL `FROM sessions` returned 20 sessions, all 'direct', for 2026-12-07..13 (read 2026-12-13 01:20 UTC)",
     "gap": "Our own test visits are counted; Shopify cannot filter internal traffic, so early session counts overstate shoppers."},
    {"event": "Checkout completed -> order (Shopify order record)", "status": "verified",
     "evidence": "Orders are read from the Admin API each shift; `test` orders are excluded from all sales figures.",
     "gap": "No real order yet, so the end-to-end path (order -> fulfilment) has not been exercised."},
    {"event": "UTM tags on owned links (TikTok bio /pages/start?utm_source=tiktok)", "status": "implemented-untested",
     "evidence": "Link built 2026-12-12; ShopifyQL showed no non-direct referrer yet.",
     "gap": "Verify a utm_source row appears in `sessions GROUP BY referrer_source` after the first post."},
    {"event": "Google & YouTube app (Google tag / conversion events)", "status": "unverified",
     "evidence": "App installed and Merchant Center linked (2026-12-12).",
     "gap": "Reading pixels needs the `read_pixels` scope (connector refused webPixel); check in Shopify admin > Customer events."},
    {"event": "TikTok / Meta / Pinterest pixels", "status": "not_installed",
     "evidence": "No ad account approved; no pixel apps installed.",
     "gap": "Install only with an approved ad test (approval-gated)."},
]


def load_metrics(path: str | None) -> dict | None:
    if not path:
        return None
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not raw.get("fetched_at"):
        raise ValueError("metrics capture needs fetched_at")
    return raw


def _first_row(metrics: dict | None, name: str) -> dict | None:
    if not metrics:
        return None
    t = (metrics.get("results") or {}).get(name)
    rows = (t or {}).get("rows") or []
    return rows[0] if rows else None


def _m(value, status, source, note=""):
    return {"value": value, "status": status, "source": source, "note": note}


def report(conn, metrics: dict | None = None) -> dict:
    snap = store_state.latest(conn)
    all_orders = db.rows(conn, "SELECT * FROM store_orders WHERE simulated=0")
    tests = [o for o in all_orders if o.get("test")]
    real = [o for o in all_orders if not o.get("test")]
    paid = [o for o in real if (o["financial_status"] or "").upper() in ("PAID", "PARTIALLY_REFUNDED", "PARTIALLY_PAID")]
    src_orders = f"Shopify orders, snapshot {snap['fetched_at']}" if snap else "no store snapshot"
    out: dict = {"generated_at": db.utcnow(), "store_snapshot": snap["fetched_at"] if snap else None,
                 "metrics_period": (metrics or {}).get("period"), "metrics_fetched_at": (metrics or {}).get("fetched_at"),
                 "excluded": {"test_orders": len(tests), "simulated_rows": "always excluded"}}
    m: dict = {}
    if snap:
        revenue = round(sum(o["total"] or 0 for o in paid), 2)
        m["orders_all_time"] = _m(len(real), "verified", src_orders)
        m["paid_revenue_all_time"] = _m(revenue, "verified", src_orders, "gross order totals incl. shipping/tax, before refunds and fees")
        m["average_order_value"] = (_m(round(revenue / len(paid), 2), "verified", src_orders) if paid
                                    else _m(None, "unavailable", src_orders, "no paid orders yet"))
        channels: dict = {}
        for o in real:
            channels[o.get("source_name") or "unknown"] = channels.get(o.get("source_name") or "unknown", 0) + 1
        m["orders_by_sales_channel"] = (_m(channels, "verified", src_orders) if real
                                        else _m(None, "unavailable", src_orders, "no orders yet"))
    else:
        for k in ("orders_all_time", "paid_revenue_all_time", "average_order_value", "orders_by_sales_channel"):
            m[k] = _m(None, "unavailable", "none", "no store snapshot imported; run the shift STORE CHECK")
    s = _first_row(metrics, "sessions")
    src_ql = f"ShopifyQL via Shopify connector, {(metrics or {}).get('period', '?')}, read {(metrics or {}).get('fetched_at', '?')}"
    if s:
        m["sessions"] = _m(int(float(s.get("sessions") or 0)), "verified", src_ql, "includes our own test visits")
        cr = s.get("conversion_rate")
        m["conversion_rate"] = _m(float(cr) if cr not in (None, "") else None, "verified", src_ql, "ratio: 0.02 = 2%")
    else:
        m["sessions"] = m["conversion_rate"] = _m(None, "unavailable", "none", "no metrics capture this run (see METRICS_QUERIES)")
    refs = (metrics or {}).get("results", {}).get("sessions_by_referrer")
    m["sessions_by_referrer"] = (_m({r.get("referrer_source"): int(float(r.get("sessions") or 0)) for r in refs.get("rows", [])},
                                    "verified", src_ql) if refs else _m(None, "unavailable", "none", "no metrics capture this run"))
    m["orders_by_utm_campaign"] = _m(None, "unavailable", "none",
                                     "needs Order.customerJourneySummary in the capture once orders exist (planned)")
    m["contribution_profit"] = _m(None, "unavailable", "product_costs",
                                  "order line items are not captured yet; per-SKU unit profit is in the Pricing Guard findings")
    for k, why in (("ad_spend", "no paid ads have been approved or run"), ("cac", "no paid acquisition"), ("roas", "no paid ads")):
        m[k] = _m(None, "not_applicable", "approvals", why)
    m["repeat_purchase_rate"] = _m(None, "unavailable", "none", "needs customer ids on orders and at least a few months of orders")
    m["email_subscribers"] = _m(None, "unavailable", "none", "Shopify customer marketing consent is not captured (needs read_customers)")
    out["metrics"] = m
    out["tracking"] = TRACKING
    out["summary"] = {k: sum(1 for v in m.values() if v["status"] == k) for k in ("verified", "estimate", "unavailable", "not_applicable")}
    return out


def to_markdown(r: dict) -> str:
    lines = [f"# Business report {r['generated_at'][:16]}Z", "",
             f"Store snapshot: {r['store_snapshot'] or 'none'} | metrics: {r['metrics_period'] or 'none'} | "
             f"test orders excluded: {r['excluded']['test_orders']}", "", "| Metric | Value | Status | Note |", "|---|---|---|---|"]
    for k, v in r["metrics"].items():
        val = "—" if v["value"] is None else (json.dumps(v["value"]) if isinstance(v["value"], dict) else v["value"])
        lines.append(f"| {k} | {val} | {v['status']} | {v['note']} |")
    lines += ["", "## Tracking", "", "| Event | Status | Gap |", "|---|---|---|"]
    lines += [f"| {t['event']} | {t['status']} | {t['gap']} |" for t in r["tracking"]]
    return "\n".join(lines) + "\n"
