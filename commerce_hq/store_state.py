"""Real store state: save a snapshot (from the Admin API or a connector capture) and read the latest one.

Snapshots never hold customer personal data: orders keep only number, date, status and total.
Everything here is real unless `simulated=1` (test fixtures pass simulated=True).
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from . import db


def normalize_graphql(d: dict) -> dict:
    """Turn the raw `data` of connectors.shopify.STORE_QUERY (from the Python client or the Shopify connector) into a snapshot."""
    products = []
    for n in d["products"]["nodes"]:
        products.append({k: n.get(k) for k in ("id", "title", "handle", "status", "tags", "totalInventory", "tracksInventory", "updatedAt")}
                        | {"media_count": len(n["media"]["nodes"]), "description_chars": len((n.get("description") or "").strip()),
                           "variants": n["variants"]["nodes"]})
    orders = [{"id": o["id"], "name": o["name"], "createdAt": o["createdAt"], "test": bool(o.get("test")),
               "sourceName": o.get("sourceName"),
               "displayFinancialStatus": o["displayFinancialStatus"], "displayFulfillmentStatus": o["displayFulfillmentStatus"],
               "total": o["totalPriceSet"]["shopMoney"]["amount"], "currency": o["totalPriceSet"]["shopMoney"]["currencyCode"]}
              for o in d["orders"]["nodes"]]
    return {"shop": d["shop"], "productsCount": d["productsCount"]["count"], "ordersCount": d["ordersCount"]["count"],
            "products": products, "orders": orders, "policies": None}


def save_snapshot(conn, state: dict, source: str, simulated: bool = False) -> int:
    shop = state["shop"]
    store = shop.get("myshopifyDomain") or shop.get("name") or "unknown"
    fetched = state.get("fetched_at") or db.utcnow()
    cur = conn.execute(
        "INSERT INTO store_snapshots(store,fetched_at,source,shop,policies,products_count,orders_count,simulated) VALUES (?,?,?,?,?,?,?,?)",
        (store, fetched, source, db.jdump(shop), db.jdump(state.get("policies")), state.get("productsCount"),
         state.get("ordersCount"), int(simulated)))
    sid = cur.lastrowid
    seen = []
    for p in state.get("products", []):
        seen.append(p["id"])
        conn.execute(
            "INSERT INTO store_products(store,gid,snapshot_id,title,handle,status,tags,total_inventory,tracks_inventory,media_count,"
            "description_chars,variants,updated_at,simulated) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?) "
            "ON CONFLICT(store,gid) DO UPDATE SET snapshot_id=excluded.snapshot_id, title=excluded.title, handle=excluded.handle, "
            "status=excluded.status, tags=excluded.tags, total_inventory=excluded.total_inventory, tracks_inventory=excluded.tracks_inventory, "
            "media_count=excluded.media_count, description_chars=excluded.description_chars, variants=excluded.variants, "
            "updated_at=excluded.updated_at, simulated=excluded.simulated",
            (store, p["id"], sid, p["title"], p.get("handle"), p["status"], db.jdump(p.get("tags") or []), p.get("totalInventory"),
             int(bool(p.get("tracksInventory"))), p.get("media_count"), p.get("description_chars"), db.jdump(p.get("variants") or []),
             p.get("updatedAt"), int(simulated)))
    # products deleted in the store disappear from the local mirror too (history stays in catalog_changes/activity)
    if seen:
        conn.execute(f"DELETE FROM store_products WHERE store=? AND gid NOT IN ({','.join('?' * len(seen))})", (store, *seen))
    else:
        conn.execute("DELETE FROM store_products WHERE store=?", (store,))
    for o in state.get("orders", []):
        conn.execute(
            "INSERT INTO store_orders(store,gid,name,created_at,financial_status,fulfillment_status,total,currency,synced_at,simulated,"
            "test,source_name) VALUES (?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(store,gid) DO UPDATE SET financial_status=excluded.financial_status, "
            "fulfillment_status=excluded.fulfillment_status, total=excluded.total, synced_at=excluded.synced_at, test=excluded.test, "
            "source_name=excluded.source_name",
            (store, o["id"], o["name"], o["createdAt"], o.get("displayFinancialStatus"), o.get("displayFulfillmentStatus"),
             float(o["total"]) if o.get("total") is not None else None, o.get("currency"), fetched, int(simulated),
             int(bool(o.get("test"))), o.get("sourceName")))
    return sid


def import_capture(conn, path: str) -> dict:
    """Load a JSON capture written from a read-only connector query (see store/snapshots/)."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    data = raw
    if "data" in raw and isinstance(raw["data"], dict):          # raw connector answer: {"data": {...STORE_QUERY...}}
        data = normalize_graphql(raw["data"]) | {"fetched_at": raw.get("fetched_at"), "policies": raw.get("policies")}
    elif isinstance(raw.get("products"), dict):                   # raw `data` object saved directly
        data = normalize_graphql(raw) | {"fetched_at": raw.get("fetched_at"), "policies": raw.get("policies")}
    if not data.get("fetched_at"):
        raise ValueError("capture needs fetched_at (when the store was read)")
    sid = save_snapshot(conn, data, raw.get("_source", "shopify_connector"), simulated=bool(raw.get("simulated")))
    db.log_activity(conn, "shopify", "store_snapshot_imported", f"{path} -> snapshot #{sid} ({len(data.get('products', []))} products, "
                                                                f"{len(data.get('orders', []))} orders)")
    return {"snapshot_id": sid}


def load_costs(conn, path: str) -> int:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    n = 0
    for c in data["costs"]:
        if c.get("basis") not in ("verified", "estimate"):
            raise ValueError(f"{c.get('sku')}: basis must be verified or estimate")
        if not c.get("source_url"):
            raise ValueError(f"{c.get('sku')}: every cost needs a source_url")
        conn.execute("INSERT INTO product_costs(sku,unit_cost,shipping_cost,basis,source_url,note,updated_at) VALUES (?,?,?,?,?,?,?) "
                     "ON CONFLICT(sku) DO UPDATE SET unit_cost=excluded.unit_cost, shipping_cost=excluded.shipping_cost, basis=excluded.basis, "
                     "source_url=excluded.source_url, note=excluded.note, updated_at=excluded.updated_at",
                     (c["sku"], float(c["unit_cost"]), float(c["shipping_cost"]), c["basis"], c["source_url"], c.get("note"), db.utcnow()))
        n += 1
    db.log_activity(conn, "pricing", "costs_loaded", f"{n} SKU cost rows from {path}")
    return n


def latest(conn) -> dict | None:
    s = db.one(conn, "SELECT * FROM store_snapshots ORDER BY id DESC LIMIT 1")
    if not s:
        return None
    s["shop"], s["policies"] = db.jload(s["shop"], {}), db.jload(s["policies"])
    s["age_hours"] = round((dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(s["fetched_at"])).total_seconds() / 3600, 1)
    return s


def products(conn, store: str | None = None) -> list[dict]:
    sql, params = "SELECT * FROM store_products", ()
    if store:
        sql, params = sql + " WHERE store=?", (store,)
    out = db.rows(conn, sql + " ORDER BY title", params)
    for p in out:
        p["tags"], p["variants"] = db.jload(p["tags"], []), db.jload(p["variants"], [])
    return out


def orders(conn, store: str | None = None, limit: int = 200) -> list[dict]:
    if store:
        return db.rows(conn, "SELECT * FROM store_orders WHERE store=? ORDER BY created_at DESC LIMIT ?", (store, limit))
    return db.rows(conn, "SELECT * FROM store_orders ORDER BY created_at DESC LIMIT ?", (limit,))


def money(conn) -> dict:
    """Actual revenue from synced orders (paid or partially refunded counted at order total; refunds tracked separately)."""
    paid = ("PAID", "PARTIALLY_REFUNDED", "PARTIALLY_PAID")
    rows = db.rows(conn, "SELECT * FROM store_orders WHERE simulated=0 AND test=0")   # test orders are never sales
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    revenue = sum(r["total"] or 0 for r in rows if (r["financial_status"] or "").upper() in paid)
    refunded = sum(r["total"] or 0 for r in rows if (r["financial_status"] or "").upper() == "REFUNDED")
    return {"orders_total": len(rows), "orders_today": sum(1 for r in rows if r["created_at"][:10] == today),
            "revenue": round(revenue, 2), "refunded_orders_value": round(refunded, 2)}


def upsert_finding(conn, agent_id: str, kind: str, subject: str, severity: str, detail: str, simulated: bool = False) -> None:
    now = db.utcnow()
    conn.execute("INSERT INTO ops_findings(agent_id,kind,subject,severity,detail,status,first_seen,last_seen,simulated) "
                 "VALUES (?,?,?,?,?,'open',?,?,?) ON CONFLICT(agent_id,kind,subject) DO UPDATE SET severity=excluded.severity, "
                 "detail=excluded.detail, status='open', last_seen=excluded.last_seen, resolved_at=NULL",
                 (agent_id, kind, subject, severity, detail, now, now, int(simulated)))


def resolve_missing(conn, agent_id: str, still_open: set[tuple[str, str]]) -> int:
    """Close this agent's open findings that the latest run no longer raised."""
    n = 0
    for f in db.rows(conn, "SELECT id, kind, subject FROM ops_findings WHERE agent_id=? AND status='open'", (agent_id,)):
        if (f["kind"], f["subject"]) not in still_open:
            conn.execute("UPDATE ops_findings SET status='resolved', resolved_at=? WHERE id=?", (db.utcnow(), f["id"]))
            n += 1
    return n
