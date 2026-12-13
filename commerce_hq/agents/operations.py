"""Store operations agents (12-15). All deterministic code, no AI cost. They read the real store mirror
(store_products / store_orders, filled by the Shopify agent) and raise findings, approval requests or drafts.
None of them changes the live store, spends money or contacts a customer on its own.

  12 Product Management   audit_catalog       launch checklist per product: photos, verified facts, stock, price, SKU, copy
  13 Pricing Guard        check_prices        margin per SKU from the cost basis; flags prices below the owner's floor
                          propose_price       records a price_change approval request (never applies it)
                          apply_price         applies an APPROVED price change (policy guard: approval + launch authorised)
  14 Order Monitor        scan_orders         unpaid / unfulfilled / late orders -> findings (development mode: alerts only)
  15 Support Drafts       draft_reply         classifies a customer message and drafts a reply from store facts; never sends
"""
from __future__ import annotations

import datetime as dt
import re

from .. import db, finance_model, store_state
from ..connectors import shopify as shop
from .base import AgentSpec, Context, TaskInputError

SEVERITY_ORDER = ["info", "low", "medium", "high", "critical"]

# ---------------------------------------------------------------------------------------------
# 12 Product Management
# ---------------------------------------------------------------------------------------------
PM_SPEC = AgentSpec(
    id="product_manager", number=12, name="Product Management", reports_to="master",
    mission="Keep every product in the live store complete, accurate and ready to sell, and say exactly what is missing.",
    responsibilities=["Audit each store product against the launch checklist", "Flag unverified supplier facts",
                      "Flag missing photos, prices, SKUs and thin descriptions", "Close findings once fixed"],
    permissions=["write_internal"],
    kpis=["open high-severity catalog findings (target 0 before launch)", "products with photos", "products with verified facts"],
    limits=["Reads the store mirror only; never edits products", "Findings are advice for the owner and the build threads"],
)

MIN_DESCRIPTION_CHARS = 250


def audit_catalog(ctx: Context) -> dict:
    snap = store_state.latest(ctx.conn)
    if not snap:
        raise TaskInputError("no store snapshot yet: run shopify.sync_store or import a capture first")
    found: set[tuple[str, str]] = set()

    def flag(kind, subject, sev, detail):
        store_state.upsert_finding(ctx.conn, PM_SPEC.id, kind, subject, sev, detail, simulated=bool(snap["simulated"]))
        found.add((kind, subject))

    prods = store_state.products(ctx.conn, snap["store"])
    for p in prods:
        name = p["title"]
        if not p["media_count"]:
            flag("no_photos", name, "high", "No product photos. Customers rarely buy without them.")
        if "verify-before-launch" in p["tags"]:
            flag("unverified_facts", name, "high", "Tagged verify-before-launch: supplier facts (materials, fit, filter life) not yet confirmed.")
        if (p["description_chars"] or 0) < MIN_DESCRIPTION_CHARS:
            flag("thin_description", name, "medium", f"Description is {p['description_chars'] or 0} characters (aim for {MIN_DESCRIPTION_CHARS}+).")
        if p["status"] == "ACTIVE" and p["tracks_inventory"] and not (p["total_inventory"] or 0) and all(
                (v.get("inventoryPolicy") or "").upper() == "DENY" for v in p["variants"]):
            flag("cannot_be_bought", name, "info", "Shown as sold out on purpose (stock 0, overselling off) until launch.")
        if p["status"] == "DRAFT":
            flag("draft", name, "info", "Draft: not visible to customers.")
        for v in p["variants"]:
            vname = f"{name} / {v.get('title')}"
            price = float(v.get("price") or 0)
            if price <= 0:
                flag("no_price", vname, "high", "Variant has no price.")
            if not v.get("sku"):
                flag("no_sku", vname, "low", "Variant has no SKU, so the pricing guard cannot find its cost.")
    if not prods:
        flag("empty_catalog", snap["store"], "high", "The store has no products.")
    resolved = store_state.resolve_missing(ctx.conn, PM_SPEC.id, found)
    counts = _counts(ctx.conn, PM_SPEC.id)
    ctx.log("catalog_audited", f"{len(prods)} products, open findings {counts}, {resolved} resolved", simulated=bool(snap["simulated"]))
    return {"products": len(prods), "open": counts, "resolved": resolved, "snapshot_id": snap["id"]}


PM_SPEC.handlers = {"audit_catalog": audit_catalog}
PM_SPEC.inputs = {"audit_catalog": []}

# ---------------------------------------------------------------------------------------------
# 13 Pricing Guard
# ---------------------------------------------------------------------------------------------
PRICING_SPEC = AgentSpec(
    id="pricing", number=13, name="Pricing Guard", reports_to="decision",
    mission="Make sure no product is sold below a safe margin, and route every price change through the owner.",
    responsibilities=["Compute margin per SKU from the recorded cost basis", "Flag prices below the owner's minimum margin",
                      "Flag SKUs with no cost basis or only estimated costs", "Request owner approval for price changes",
                      "Apply only approved price changes, with history"],
    permissions=["write_internal", "price_change"],
    kpis=["SKUs with a verified cost basis", "SKUs below minimum margin (target 0)", "price changes with an approval (100%)"],
    limits=["Never changes a price without an approved price_change approval and the owner's launch authorisation",
            "Uses the owner's financial_limits; cannot change them"],
)


def sku_economics(conn, price: float, cost: dict, ad_cost: float) -> dict:
    a = finance_model.DEFAULT_ASSUMPTIONS
    return finance_model.unit_economics(price, cost["unit_cost"], cost["shipping_cost"], payment_pct=a["payment_pct"],
                                        payment_fixed=a["payment_fixed"], fulfillment_per_order=a["fulfillment_per_order"],
                                        refund_rate=a["refund_rate"], customs_rate=a["customs_rate"], cac=ad_cost)


def check_prices(ctx: Context) -> dict:
    snap = store_state.latest(ctx.conn)
    if not snap:
        raise TaskInputError("no store snapshot yet")
    limits = db.get_setting(ctx.conn, "financial_limits", {})
    min_pct, min_abs = limits.get("min_contribution_pct", 0.15), limits.get("min_contribution_usd", 8.0)
    ad_cost = float(ctx.payload.get("ad_cost_per_order", 0.0))   # launch plan: no paid ads (research pass 5)
    costs = {c["sku"]: c for c in db.rows(ctx.conn, "SELECT * FROM product_costs")}
    found, table = set(), []

    def flag(kind, subject, sev, detail):
        store_state.upsert_finding(ctx.conn, PRICING_SPEC.id, kind, subject, sev, detail, simulated=bool(snap["simulated"]))
        found.add((kind, subject))

    for p in store_state.products(ctx.conn, snap["store"]):
        for v in p["variants"]:
            sku, price = v.get("sku"), float(v.get("price") or 0)
            label = f"{sku or '?'} ({p['title']} / {v.get('title')})"
            c = costs.get(sku or "")
            if not c:
                flag("no_cost_basis", label, "high", "No recorded cost for this SKU: margin unknown.")
                table.append({"sku": sku, "price": price, "status": "unknown"})
                continue
            e = sku_economics(ctx.conn, price, c, ad_cost)
            row = {"sku": sku, "product": p["title"], "variant": v.get("title"), "price": price, "cost_basis": c["basis"],
                   "landed_cost": e["landed_cost"], "contribution": e["contribution"], "contribution_pct": e["contribution_pct"],
                   "break_even_ad_cost": e["break_even_cac"], "source_url": c["source_url"]}
            if e["contribution"] < min_abs or (e["contribution_pct"] or 0) < min_pct:
                floor = _floor_price(c, min_abs, min_pct, ad_cost)
                flag("below_min_margin", label, "high",
                     f"Contribution ${e['contribution']:.2f} ({(e['contribution_pct'] or 0) * 100:.0f}%) is under the owner's floor "
                     f"(${min_abs:.2f} and {min_pct * 100:.0f}%). Lowest safe price about ${floor:.2f}.")
                row["status"], row["min_safe_price"] = "below_floor", floor
            else:
                row["status"] = "ok"
            if c["basis"] != "verified":
                flag("estimated_cost", label, "medium", f"Cost is an estimate ({c.get('note') or c['source_url']}); verify with the sample order.")
            table.append(row)
    resolved = store_state.resolve_missing(ctx.conn, PRICING_SPEC.id, found)
    ctx.log("prices_checked", f"{len(table)} SKUs, {sum(1 for r in table if r['status'] == 'below_floor')} below floor, "
                              f"ad cost/order assumed ${ad_cost:.2f}", simulated=bool(snap["simulated"]))
    return {"skus": table, "ad_cost_per_order": ad_cost, "resolved": resolved}


def _floor_price(c: dict, min_abs: float, min_pct: float, ad_cost: float) -> float:
    price = c["unit_cost"] + c["shipping_cost"]
    while price < 10_000:
        e = finance_model.unit_economics(price, c["unit_cost"], c["shipping_cost"], **{
            k: finance_model.DEFAULT_ASSUMPTIONS[k] for k in ("payment_pct", "payment_fixed", "fulfillment_per_order", "refund_rate", "customs_rate")},
            cac=ad_cost)
        if e["contribution"] >= min_abs and e["contribution_pct"] >= min_pct:
            return round(price, 2)
        price += 0.5
    return price


def propose_price(ctx: Context) -> dict:
    ctx.require("sku", "new_price", "reason")
    sku, new = ctx.payload["sku"], float(ctx.payload["new_price"])
    for p in store_state.products(ctx.conn):
        for v in p["variants"]:
            if v.get("sku") == sku:
                from .. import policy
                aid = policy.request_approval(ctx.conn, "price_change", f"{sku}: ${float(v['price']):.2f} -> ${new:.2f} ({ctx.payload['reason']})",
                                              {"store": p["store"], "product_gid": p["gid"], "variant_gid": v["id"], "sku": sku,
                                               "old_price": float(v["price"]), "new_price": new}, PRICING_SPEC.id)
                ctx.message("master", "approval_request", {"approval_id": aid, "sku": sku})
                return {"approval_id": aid}
    raise TaskInputError(f"SKU {sku} not in the store mirror")


def apply_price(ctx: Context) -> dict:
    ctx.require("approval_id")
    aid = int(ctx.payload["approval_id"])
    ap = db.one(ctx.conn, "SELECT * FROM approvals WHERE id=?", (aid,))
    if not ap:
        raise TaskInputError("approval not found")
    ctx.guard("price_change", approval_id=aid)          # approved + commercial launch authorised + right mode
    p = db.jload(ap["payload"], {})
    store = shop.store_for(ctx.conn)
    if store.simulated:
        raise TaskInputError("price changes apply to the real store only")
    v = store.set_variant_price(p["product_gid"], p["variant_gid"], float(p["new_price"]), PRICING_SPEC.id, before={"price": p["old_price"]})
    ctx.conn.execute("UPDATE approvals SET note=COALESCE(note,'') || ' | applied ' || ? WHERE id=?", (db.utcnow(), aid))
    ctx.log("price_changed", f"{p['sku']} ${p['old_price']:.2f} -> ${float(p['new_price']):.2f} (approval #{aid})")
    return {"variant": v}


PRICING_SPEC.handlers = {"check_prices": check_prices, "propose_price": propose_price, "apply_price": apply_price}
PRICING_SPEC.inputs = {"check_prices": [], "propose_price": ["sku", "new_price", "reason"], "apply_price": ["approval_id"]}

# ---------------------------------------------------------------------------------------------
# 14 Order Monitor (fulfilment monitoring, development mode)
# ---------------------------------------------------------------------------------------------
ORDERS_SPEC = AgentSpec(
    id="orders", number=14, name="Order & Fulfilment Monitor", reports_to="master",
    mission="Notice every order that is unpaid, waiting to ship or late, before the customer has to ask.",
    responsibilities=["Watch synced orders", "Flag unpaid orders", "Flag paid orders not shipped within the promise",
                      "Escalate orders that break the shipping promise"],
    permissions=["write_internal"],
    kpis=["paid orders unfulfilled > 48h (target 0)", "orders past the shipping promise (target 0)"],
    limits=["Alerts only: does not place supplier orders (approval-gated supplier_order) or contact customers",
            "Reads order number, status and total only; no customer personal data"],
)

UNFULFILLED_WARN_H, UNFULFILLED_CRIT_H, UNPAID_WARN_H = 48, 24 * 5, 24
SHIP_PROMISE_DAYS = 15   # "7 to 15 business days" (docs/STORE_BUILD.md); calendar days used as a conservative check


def scan_orders(ctx: Context) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    found, summary = set(), {"orders": 0, "unpaid": 0, "awaiting_shipment": 0, "late": 0}

    def flag(kind, subject, sev, detail, sim):
        store_state.upsert_finding(ctx.conn, ORDERS_SPEC.id, kind, subject, sev, detail, simulated=sim)
        found.add((kind, subject))

    for o in store_state.orders(ctx.conn, limit=1000):
        if o.get("test"):          # Shopify test order (bogus gateway / test mode): never a real customer
            summary["test_orders_skipped"] = summary.get("test_orders_skipped", 0) + 1
            continue
        summary["orders"] += 1
        age_h = (now - dt.datetime.fromisoformat(o["created_at"].replace("Z", "+00:00"))).total_seconds() / 3600
        fin, ful, sim = (o["financial_status"] or "").upper(), (o["fulfillment_status"] or "").upper(), bool(o["simulated"])
        if fin in ("REFUNDED", "VOIDED") or ful == "FULFILLED":
            continue
        if fin in ("PENDING", "AUTHORIZED") and age_h > UNPAID_WARN_H:
            summary["unpaid"] += 1
            flag("unpaid", o["name"], "medium", f"Payment still {fin.lower()} after {age_h:.0f} h.", sim)
        if fin in ("PAID", "PARTIALLY_PAID", "PARTIALLY_REFUNDED"):
            summary["awaiting_shipment"] += 1
            if age_h > SHIP_PROMISE_DAYS * 24:
                summary["late"] += 1
                flag("past_ship_promise", o["name"], "critical", f"Paid {age_h / 24:.0f} days ago and not shipped: past the {SHIP_PROMISE_DAYS}-day promise.", sim)
            elif age_h > UNFULFILLED_CRIT_H:
                flag("unfulfilled", o["name"], "high", f"Paid {age_h / 24:.1f} days ago, not shipped yet.", sim)
            elif age_h > UNFULFILLED_WARN_H:
                flag("unfulfilled", o["name"], "medium", f"Paid {age_h:.0f} h ago, not shipped yet.", sim)
    resolved = store_state.resolve_missing(ctx.conn, ORDERS_SPEC.id, found)
    ctx.log("orders_scanned", f"{summary} resolved={resolved}")
    return {**summary, "resolved": resolved}


ORDERS_SPEC.handlers = {"scan_orders": scan_orders}
ORDERS_SPEC.inputs = {"scan_orders": []}

# ---------------------------------------------------------------------------------------------
# 15 Support Drafts
# ---------------------------------------------------------------------------------------------
SUPPORT_SPEC = AgentSpec(
    id="support", number=15, name="Customer Support Drafts", reports_to="master",
    mission="Answer customers quickly and honestly by drafting replies from the store's real policies and order status.",
    responsibilities=["Classify customer messages", "Draft replies from store policy facts and order status",
                      "Mark anything sensitive (refund disputes, safety, legal) for a human", "Never promise what the store cannot do"],
    permissions=["write_internal"],
    kpis=["drafts created within 5 minutes of a message", "drafts needing human edits", "messages marked for a human"],
    limits=["Drafts only: sending is an approval-gated external_message, and no inbox is connected yet",
            "No health claims, no refund promises beyond the written policy"],
)

# Store facts the drafts may state. Source: docs/STORE_BUILD.md (owner-delegated decisions, 2026-12-12).
STORE_FACTS = {
    "brand": "Kindwater",
    "ship_window": "7 to 15 business days",
    "shipping_cost": "free standard shipping in the US",
    "return_days": 30,
    "return_exception": "used cartridges can't be returned unless they are faulty",
    "damaged": "we replace damaged items free of charge",
    "cartridge_life": "roughly every 2 to 3 months",
}

INTENTS = [
    ("safety_or_legal", r"\b(rash|burn|allerg|injur|sick|hospital|lawyer|lawsuit|chargeback|dispute|fraud|scam)\w*"),
    ("cancel", r"\bcancel\w*"),
    ("refund_return", r"\b(refund|return|money back|send it back|exchange)\w*"),
    ("damaged", r"\b(broken|damaged|leak\w*|cracked|defect\w*|doesn'?t work|not working)\b"),
    ("order_status", r"\b(where is|where's|tracking|track|status|hasn'?t arrived|not arrived|still waiting|when will)\b"),
    ("shipping", r"\b(ship\w*|deliver\w*|how long)\b"),
    ("product_question", r"\b(fit|size|cartridge|filter|install|hard water|chlorine|vitamin|replace)\w*"),
]


def classify(message: str) -> str:
    m = message.lower()
    for intent, pat in INTENTS:
        if re.search(pat, m):
            return intent
    return "other"


def _order_line(conn, order_name: str | None) -> tuple[str, str | None]:
    if not order_name:
        return "", None
    name = order_name if order_name.startswith("#") else f"#{order_name}"
    o = db.one(conn, "SELECT * FROM store_orders WHERE name=?", (name,))
    if not o:
        return (f"I couldn't find order {name} on our side yet. Could you double-check the number from your confirmation email?", name)
    ful = (o["fulfillment_status"] or "unfulfilled").replace("_", " ").lower()
    fin = (o["financial_status"] or "").replace("_", " ").lower()
    return (f"Order {name} is currently: payment {fin}, shipping status {ful}.", name)


def draft_reply(ctx: Context) -> dict:
    ctx.require("message")
    msg = str(ctx.payload["message"])[:4000]
    intent = classify(msg)
    f = STORE_FACTS
    order_text, order_name = _order_line(ctx.conn, ctx.payload.get("order_name"))
    needs_human = intent in ("safety_or_legal", "cancel", "other")
    body = {
        "order_status": f"Thanks for checking in. {order_text or 'Could you send me your order number so I can look it up?'} "
                        f"Orders ship free in the US and usually arrive in {f['ship_window']}. As soon as it ships you'll get a tracking link by email.",
        "shipping": f"We offer {f['shipping_cost']}, and orders usually arrive in {f['ship_window']}. You'll get a tracking link by email once your order ships. {order_text}",
        "refund_return": f"I'm sorry it's not working out. You can return items within {f['return_days']} days of delivery; {f['return_exception']}. "
                         f"Reply with your order number and what you'd like to return, and I'll send the next steps. {order_text}",
        "damaged": f"I'm sorry it arrived like that. {f['damaged'].capitalize()}. Could you reply with your order number and a photo of the damage? {order_text}",
        "product_question": f"Good question. The Kindwater head fits a standard US 1/2-inch shower arm, and the cartridge should be replaced {f['cartridge_life']}. "
                            "It's a filtered shower head, not a water softener or a drinking-water filter. If you tell me a bit more about your setup I'm happy to help.",
        "cancel": f"I've passed your cancellation request to the team and we'll confirm by email. {order_text}",
        "safety_or_legal": "Thank you for telling us, and I'm sorry. A member of our team will reply to you personally as soon as possible.",
        "other": "Thanks for your message. A member of our team will get back to you shortly.",
    }[intent]
    draft = re.sub(r"\s+", " ", f"Hi{(' ' + ctx.payload['customer_name']) if ctx.payload.get('customer_name') else ''}, {body} "
                               f"Warmly, the {f['brand']} team").strip()
    cur = ctx.conn.execute("INSERT INTO support_drafts(created_at,channel,customer_ref,message,intent,order_name,draft,needs_human,status,agent_id,simulated) "
                           "VALUES (?,?,?,?,?,?,?,?,'draft',?,?)", (db.utcnow(), ctx.payload.get("channel", "email"), ctx.payload.get("customer_ref"),
                                                                     msg, intent, order_name, draft, int(needs_human), SUPPORT_SPEC.id,
                                                                     int(bool(ctx.payload.get("simulated")))))
    ctx.log("support_draft_created", f"#{cur.lastrowid} intent={intent} needs_human={needs_human}", simulated=bool(ctx.payload.get("simulated")))
    return {"draft_id": cur.lastrowid, "intent": intent, "needs_human": needs_human, "draft": draft}


SUPPORT_SPEC.handlers = {"draft_reply": draft_reply}
SUPPORT_SPEC.inputs = {"draft_reply": ["message"]}


def _counts(conn, agent_id: str) -> dict:
    return {r["severity"]: r["n"] for r in db.rows(conn, "SELECT severity, COUNT(*) n FROM ops_findings WHERE agent_id=? AND status='open' GROUP BY severity", (agent_id,))}


SPECS = [PM_SPEC, PRICING_SPEC, ORDERS_SPEC, SUPPORT_SPEC]
