"""Launch readiness: one checklist built from recorded facts only.

Each item is `done`, `todo` or `unknown` (the system cannot see it: the owner confirms it), and names who acts.
Items the API cannot read (payments, store password) stay `unknown` until the owner confirms them with
`confirm_owner_step` (stored as an owner setting, never written by an agent).
"""
from __future__ import annotations

from . import db, store_state

# Steps only the owner can do or see. Prices are what the owner would pay; sources in docs/MAIN_PLAN.md.
OWNER_STEPS = {
    "payments_on": "Turn on payments in Shopify (Settings > Payments). Needs bank details: owner only.",
    "store_name": "Rename the store from 'Ma boutique' to Kindwater (Settings > General).",
    "language_english": "Switch the store language from French to English (Settings > Languages).",
    "password_removed": "Remove the storefront password (Online Store > Preferences) on launch day.",
    "sample_approved": "Approve a ~$20 sample order so product facts and photos can be verified.",
}


def _owner_confirmed(conn) -> dict:
    return db.get_setting(conn, "owner_confirmed_steps", {}) or {}


def checklist(conn) -> dict:
    snap = store_state.latest(conn)
    conf = _owner_confirmed(conn)
    items = []

    def add(key, label, status, who, evidence):
        items.append({"key": key, "label": label, "status": status, "who": who, "evidence": evidence})

    if not snap:
        add("store_connected", "Store state read by the system", "todo", "system", "No snapshot yet: run shopify.sync_store.")
        return _wrap(items, None)
    shop = snap["shop"]
    src = f"snapshot #{snap['id']} ({snap['source']}, {snap['fetched_at']})"
    plan = (shop.get("plan") or {}).get("publicDisplayName") or (shop.get("plan") or {}).get("displayName")
    dev = (shop.get("plan") or {}).get("partnerDevelopment")
    add("paid_plan", "Paid Shopify plan that can take real orders", "done" if plan and not dev else "todo", "owner", f"plan: {plan or 'unknown'}; {src}")
    add("store_name", "Store name is the brand (Kindwater)", "done" if (shop.get("name") or "").lower() == "kindwater" else "todo",
        "owner", f"current name: {shop.get('name')!r}; {src}")
    prods = store_state.products(conn, snap["store"])
    active = [p for p in prods if p["status"] == "ACTIVE"]
    add("products_listed", "Products listed", "done" if active else "todo", "system", f"{len(active)} active of {len(prods)}")
    no_photo = [p["title"] for p in prods if not p["media_count"]]
    add("photos", "Every product has photos", "todo" if no_photo or not prods else "done", "system + owner (sample)",
        "missing: " + ", ".join(no_photo) if no_photo else "all products have media")
    unverified = [p["title"] for p in prods if "verify-before-launch" in p["tags"]]
    add("facts_verified", "Product facts verified against the supplier/sample", "todo" if unverified else "done", "system + owner (sample)",
        "still tagged verify-before-launch: " + ", ".join(unverified) if unverified else "no unverified tags")
    stocked = [p for p in active if (p["total_inventory"] or 0) > 0 or any((v.get("inventoryPolicy") or "").upper() == "CONTINUE" for v in p["variants"])]
    add("buyable", "Products can be bought (stock set or dropship overselling on)", "done" if active and len(stocked) == len(active) else "todo",
        "system after supplier is chosen", f"{len(stocked)} of {len(active)} active products buyable")
    pol = snap["policies"]
    if pol is None:
        add("policies", "Refund, shipping, privacy and terms policies in English", "unknown", "owner", "the app's API scopes cannot read policies")
    else:
        have = {p["type"]: p.get("language") for p in pol}
        need = ["REFUND_POLICY", "SHIPPING_POLICY", "PRIVACY_POLICY", "TERMS_OF_SERVICE"]
        bad = [t for t in need if t not in have or (have[t] and have[t] != "en")]
        add("policies", "Refund, shipping, privacy and terms policies in English", "todo" if bad else "done", "owner (paste texts from store/policies/)",
            "missing or not English: " + ", ".join(bad) if bad else "all four present in English")
    open_high = conn.execute("SELECT COUNT(*) FROM ops_findings WHERE status='open' AND severity IN ('high','critical') AND agent_id='pricing' AND kind='below_min_margin'").fetchone()[0]
    costs_verified = conn.execute("SELECT COUNT(*) FROM product_costs WHERE basis='verified'").fetchone()[0]
    costs_all = conn.execute("SELECT COUNT(*) FROM product_costs").fetchone()[0]
    add("margins", "Every price clears the owner's minimum margin", "todo" if open_high or not costs_all else "done", "system",
        f"{open_high} SKU(s) below floor; {costs_verified} of {costs_all} costs verified")
    for key, text in OWNER_STEPS.items():
        if key in ("store_name",):
            continue
        add(key, text, "done" if conf.get(key) else "unknown", "owner", f"confirmed {conf[key]}" if conf.get(key) else "not confirmed by the owner yet")
    add("launch_authorized", "Owner authorises commercial launch in the Command Center", "done" if db.get_setting(conn, "commercial_launch_authorized", False) else "todo",
        "owner", "setting commercial_launch_authorized")
    return _wrap(items, snap)


def _wrap(items, snap):
    n = {s: sum(1 for i in items if i["status"] == s) for s in ("done", "todo", "unknown")}
    return {"ready": n["todo"] == 0 and n["unknown"] == 0, "counts": n, "items": items,
            "snapshot": {"id": snap["id"], "fetched_at": snap["fetched_at"], "source": snap["source"], "age_hours": snap["age_hours"]} if snap else None}


def confirm_owner_step(conn, key: str, who: str) -> None:
    if key not in OWNER_STEPS:
        raise KeyError(key)
    conf = _owner_confirmed(conn)
    conf[key] = db.utcnow()
    db.set_setting(conn, "owner_confirmed_steps", conf, who)
    db.log_activity(conn, "owner", "owner_step_confirmed", key, level="security")
