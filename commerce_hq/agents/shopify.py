"""Agent 10 Shopify Development.

Workflows:
  capability_check   refresh the integration capability matrix (what is supported/tested/simulated/blocked).
  sync_catalog       read products from the connected store (or the simulated store) into the activity log.
  create_draft       create a DRAFT product for an opportunity that passed QA (never published here).
  archive_product    archive a product (approval-gated outside development/simulation).
  sync_store         read the real store (shop, products, variants, stock, photos count, orders without customer data)
                     into the store mirror that the operations agents use. Read-only.
"""
from __future__ import annotations

from .. import db
from ..connectors import shopify as shop
from .base import AgentSpec, Context, TaskInputError

SPEC = AgentSpec(
    id="shopify", number=10, name="Shopify Development", reports_to="master",
    mission="Connect Commerce AI HQ to Shopify safely, with least privilege and a full change history.",
    responsibilities=["Maintain the integration capability matrix", "Read the product catalog",
                      "Create draft products for verified opportunities", "Archive (never delete) products",
                      "Record every catalog change"],
    permissions=["shopify_read", "shopify_create_draft", "shopify_archive", "write_internal"],
    kpis=["API error rate", "catalog sync freshness", "changes with complete history (target 100%)"],
    limits=["Never publishes products (approval-gated action)", "Never deletes products: archive only",
            "Uses a development store or the simulated store until launch is authorized"],
)


def capability_check(ctx: Context) -> dict:
    real = shop.AdminGraphQL.from_env(ctx.conn)
    if real is None:
        status_real = "blocked"
        import os
        missing = [v for v in ("SHOPIFY_SHOP", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET") if not os.environ.get(v)]
        note = f"Missing environment variable(s): {', '.join(missing)} (see BLOCKERS.md)."
    else:
        try:
            real.list_products(1)
            status_real, note = "tested", f"read_products OK against {real.shop}"
        except Exception as e:  # noqa: BLE001
            status_real, note = "blocked", f"credential present but call failed: {type(e).__name__}: {str(e)[:200]}"
    for cap in ("read_products", "create_draft_product", "archive_product"):
        ctx.conn.execute("INSERT INTO integrations(integration,capability,status,notes,checked_at) VALUES (?,?,?,?,?) "
                         "ON CONFLICT(integration,capability) DO UPDATE SET status=excluded.status, notes=excluded.notes, checked_at=excluded.checked_at",
                         ("shopify_admin_graphql", cap, status_real if cap == "read_products" or status_real == "blocked" else "implemented_untested",
                          note, db.utcnow()))
    ctx.log("shopify_capability_check", note)
    return {"real_store": status_real, "note": note}


def sync_catalog(ctx: Context) -> dict:
    ctx.guard("shopify_read")
    store = shop.store_for(ctx.conn)
    products = store.list_products(50)
    ctx.log("catalog_synced", f"{len(products)} products from {store.name}", simulated=store.simulated)
    return {"store": store.name, "simulated": store.simulated, "count": len(products)}


def create_draft(ctx: Context) -> dict:
    ctx.require("opportunity_id")
    oid = int(ctx.payload["opportunity_id"])
    opp = db.one(ctx.conn, "SELECT * FROM opportunities WHERE id=?", (oid,))
    if not opp:
        raise TaskInputError("opportunity not found")
    d = db.one(ctx.conn, "SELECT * FROM decisions WHERE opportunity_id=? ORDER BY id DESC LIMIT 1", (oid,))
    store = shop.store_for(ctx.conn)
    if not store.simulated and not (d and d["verification_status"] == "passed"):
        raise TaskInputError("real drafts only for opportunities whose latest decision passed QA verification")
    ctx.guard("shopify_create_draft")
    p = store.create_draft(ctx.payload.get("title") or opp["product_name"], opp["estimated_price"], oid, ctx.spec.id)
    ctx.log("draft_product_created", f"{p['id']} '{p['title']}' on {store.name}", simulated=store.simulated)
    return {"product": p, "simulated": store.simulated}


def archive_product(ctx: Context) -> dict:
    ctx.require("product_id")
    store = shop.store_for(ctx.conn)
    if not store.simulated:
        ctx.guard("shopify_archive", approval_id=ctx.payload.get("approval_id"))
    p = store.archive(ctx.payload["product_id"], ctx.spec.id)
    ctx.log("product_archived", f"{p['id']} on {store.name}", simulated=store.simulated)
    return {"product": p, "simulated": store.simulated}


def sync_store(ctx: Context) -> dict:
    ctx.guard("shopify_read")
    real = shop.AdminGraphQL.from_env(ctx.conn)
    if real is None:
        raise TaskInputError("no store credentials in this environment (SHOPIFY_SHOP / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET)")
    from .. import store_state
    state = real.store_state()
    sid = store_state.save_snapshot(ctx.conn, state, "admin_api")
    ctx.log("store_synced", f"snapshot #{sid}: {state['productsCount']} products, {state['ordersCount']} orders from {real.shop}")
    return {"snapshot_id": sid, "products": state["productsCount"], "orders": state["ordersCount"]}


SPEC.handlers = {"sync_store": sync_store, "capability_check": capability_check, "sync_catalog": sync_catalog,
                 "create_draft": create_draft, "archive_product": archive_product}
SPEC.inputs = {"sync_store": [], "capability_check": [], "sync_catalog": [], "create_draft": ["opportunity_id"], "archive_product": ["product_id"]}
