"""Shopify adapters behind one interface.

SimulatedStore   DB-backed stand-in used until a real development store is connected. Every row it writes is
                 flagged simulated and shown as SIMULATED on the dashboard.
AdminGraphQL     Real Admin GraphQL API client (version pinned below). Authentication uses the client credentials
                 grant for a Dev Dashboard app installed on a store in the owner's organization (tokens expire
                 after ~24h and are re-requested). Credentials come only from environment variables / secret store.
                 Status: verified live 2026-12-12 on wnejeq-hg (reads + draft create/archive/delete) via
                 scripts/shopify_live_check.py. See docs/INTEGRATIONS.md.
Only least-privilege scopes are needed: read_products, write_products (drafts/archive), later read_orders.
"""
from __future__ import annotations

import os
import re
import time

import httpx

from .. import db

API_VERSION = "2026-10"

PRODUCTS_QUERY = """
query Products($first: Int!) {
  products(first: $first, sortKey: UPDATED_AT, reverse: true) {
    nodes { id title status updatedAt totalInventory
            variants(first: 1) { nodes { price } } }
  }
}"""

SHOP_QUERY = """
query ShopInfo {
  shop { name myshopifyDomain currencyCode plan { publicDisplayName partnerDevelopment shopifyPlus } }
  productsCount { count }
  locations(first: 5) { nodes { name isActive } }
}"""

# Full read of store state for the operations agents. Orders: no customer fields on purpose (privacy).
STORE_QUERY = """
query StoreState {
  shop { name myshopifyDomain currencyCode ianaTimezone setupRequired plan { publicDisplayName partnerDevelopment } }
  productsCount { count }
  ordersCount { count }
  products(first: 100, sortKey: UPDATED_AT, reverse: true) {
    nodes { id title handle status tags totalInventory tracksInventory updatedAt description
            media(first: 10) { nodes { id } }
            variants(first: 50) { nodes { id title price compareAtPrice sku inventoryPolicy inventoryQuantity } } }
  }
  orders(first: 100, sortKey: CREATED_AT, reverse: true) {
    nodes { id name createdAt test sourceName displayFinancialStatus displayFulfillmentStatus
            totalPriceSet { shopMoney { amount currencyCode } } }
  }
}"""

VARIANT_PRICE_UPDATE = """
mutation SetPrice($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { id price }
    userErrors { field message }
  }
}"""

PRODUCT_CREATE = """
mutation CreateDraft($product: ProductCreateInput!) {
  productCreate(product: $product) {
    product { id title status }
    userErrors { field message }
  }
}"""

PRODUCT_ARCHIVE = """
mutation Archive($product: ProductUpdateInput!) {
  productUpdate(product: $product) {
    product { id status }
    userErrors { field message }
  }
}"""


class ShopifyError(Exception):
    pass


def _safe_error(r, secret: str | None) -> str:
    """Shopify's own error text (useful to tell 'app not installed' from 'shop not allowed'), never the secret."""
    try:
        b = r.json()
        msg = b.get("error_description") or b.get("error") or b.get("errors") or b
    except ValueError:
        m = re.search(r"<title>(.*?)</title>", r.text, re.S)   # Shopify answers OAuth errors with an HTML page
        msg = m.group(1).strip() if m else r.text
    msg = str(msg)[:300]
    return msg.replace(secret, "***") if secret else msg


class SimulatedStore:
    name = "simulated"
    simulated = True

    def __init__(self, conn):
        self.conn = conn

    def list_products(self, first: int = 50) -> list[dict]:
        return db.rows(self.conn, "SELECT gid id, title, status, price FROM sim_products ORDER BY id DESC LIMIT ?", (first,))

    def create_draft(self, title: str, price: float | None, opportunity_id: int | None, agent_id: str) -> dict:
        n = self.conn.execute("SELECT COUNT(*) FROM sim_products").fetchone()[0] + 1
        gid = f"gid://shopify/Product/SIM-{n}"
        now = db.utcnow()
        self.conn.execute("INSERT INTO sim_products(gid,title,status,price,opportunity_id,created_at,updated_at) "
                          "VALUES (?,?,'DRAFT',?,?,?,?)", (gid, title, price, opportunity_id, now, now))
        self._history(gid, "create_draft", None, {"title": title, "status": "DRAFT", "price": price}, agent_id)
        return {"id": gid, "title": title, "status": "DRAFT"}

    def archive(self, gid: str, agent_id: str) -> dict:
        before = db.one(self.conn, "SELECT status FROM sim_products WHERE gid=?", (gid,))
        if not before:
            raise ShopifyError(f"{gid} not found")
        self.conn.execute("UPDATE sim_products SET status='ARCHIVED', updated_at=? WHERE gid=?", (db.utcnow(), gid))
        self._history(gid, "archive", before, {"status": "ARCHIVED"}, agent_id)
        return {"id": gid, "status": "ARCHIVED"}

    def _history(self, gid, change, before, after, agent_id):
        self.conn.execute("INSERT INTO catalog_changes(ts,store,product_gid,change,before,after,agent_id,simulated) "
                          "VALUES (?,?,?,?,?,?,?,1)", (db.utcnow(), "simulated", gid, change, db.jdump(before), db.jdump(after), agent_id))


class AdminGraphQL:
    simulated = False

    def __init__(self, conn, shop: str, client_id: str, client_secret: str, transport=None):
        shop = shop.strip().lower().removeprefix("https://").rstrip("/")
        if not shop.endswith(".myshopify.com"):
            shop = f"{shop}.myshopify.com"          # Shopify docs use the bare subdomain for SHOPIFY_SHOP
        if not shop.replace(".myshopify.com", "").replace("-", "").isalnum():
            raise ShopifyError("SHOPIFY_SHOP must be the store's myshopify subdomain")
        self.conn, self.shop, self.name = conn, shop, shop
        self._cid, self._secret, self._transport = client_id, client_secret, transport
        self._token, self._token_exp = None, 0.0

    @classmethod
    def from_env(cls, conn):
        shop, cid, secret = (os.environ.get(k) for k in ("SHOPIFY_SHOP", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET"))
        if not (shop and cid and secret):
            return None
        return cls(conn, shop, cid, secret)

    def _http(self):
        return httpx.Client(timeout=30, transport=self._transport)

    def token(self) -> str:
        if self._token and time.time() < self._token_exp - 300:
            return self._token
        with self._http() as c:
            r = c.post(f"https://{self.shop}/admin/oauth/access_token",
                       data={"grant_type": "client_credentials", "client_id": self._cid, "client_secret": self._secret})
        if r.status_code != 200:
            raise ShopifyError(f"token request failed: HTTP {r.status_code}: {_safe_error(r, self._secret)}")
        body = r.json()
        self._token = body["access_token"]
        self._token_exp = time.time() + float(body.get("expires_in", 86399))
        return self._token

    def graphql(self, query: str, variables: dict) -> dict:
        for attempt in range(3):
            with self._http() as c:
                r = c.post(f"https://{self.shop}/admin/api/{API_VERSION}/graphql.json",
                           headers={"X-Shopify-Access-Token": self.token(), "Content-Type": "application/json"},
                           json={"query": query, "variables": variables})
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            if r.status_code != 200:
                raise ShopifyError(f"GraphQL HTTP {r.status_code}")
            body = r.json()
            errs = body.get("errors") or []
            if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in errs):
                time.sleep(2 ** attempt)
                continue
            if errs:
                raise ShopifyError("; ".join(e.get("message", "") for e in errs)[:500])
            return body["data"]
        raise ShopifyError("Shopify API kept throttling or failing after 3 attempts")

    def shop_info(self) -> dict:
        """Read-only: store name, plan, product count, locations."""
        return self.graphql(SHOP_QUERY, {})

    def store_state(self) -> dict:
        """Read-only snapshot in the shape store_state.save_snapshot() expects."""
        from ..store_state import normalize_graphql
        return normalize_graphql(self.graphql(STORE_QUERY, {}))

    def set_variant_price(self, product_gid: str, variant_gid: str, price: float, agent_id: str, before=None) -> dict:
        """Change one variant's price. Callers must pass the policy guard (price_change + approved approval) first."""
        res = self.graphql(VARIANT_PRICE_UPDATE, {"productId": product_gid,
                                                  "variants": [{"id": variant_gid, "price": f"{price:.2f}"}]})["productVariantsBulkUpdate"]
        if res["userErrors"]:
            raise ShopifyError("; ".join(e["message"] for e in res["userErrors"]))
        self.conn.execute("INSERT INTO catalog_changes(ts,store,product_gid,change,before,after,agent_id,simulated) "
                          "VALUES (?,?,?,?,?,?,?,0)", (db.utcnow(), self.shop, product_gid, "price_change",
                                                       db.jdump(before), db.jdump({"variant": variant_gid, "price": price}), agent_id))
        return res["productVariants"][0]

    def list_products(self, first: int = 50) -> list[dict]:
        nodes = self.graphql(PRODUCTS_QUERY, {"first": first})["products"]["nodes"]
        return [{"id": n["id"], "title": n["title"], "status": n["status"],
                 "price": float(n["variants"]["nodes"][0]["price"]) if n["variants"]["nodes"] else None} for n in nodes]

    def create_draft(self, title: str, price: float | None, opportunity_id: int | None, agent_id: str) -> dict:
        # Always DRAFT: publishing is a separate, approval-gated action. Price is set later on the variant.
        res = self.graphql(PRODUCT_CREATE, {"product": {"title": title, "status": "DRAFT"}})["productCreate"]
        if res["userErrors"]:
            raise ShopifyError("; ".join(e["message"] for e in res["userErrors"]))
        p = res["product"]
        self.conn.execute("INSERT INTO catalog_changes(ts,store,product_gid,change,before,after,agent_id,simulated) "
                          "VALUES (?,?,?,?,?,?,?,0)", (db.utcnow(), self.shop, p["id"], "create_draft", None, db.jdump(p), agent_id))
        return p

    def archive(self, gid: str, agent_id: str) -> dict:
        res = self.graphql(PRODUCT_ARCHIVE, {"product": {"id": gid, "status": "ARCHIVED"}})["productUpdate"]
        if res["userErrors"]:
            raise ShopifyError("; ".join(e["message"] for e in res["userErrors"]))
        self.conn.execute("INSERT INTO catalog_changes(ts,store,product_gid,change,before,after,agent_id,simulated) "
                          "VALUES (?,?,?,?,?,?,?,0)", (db.utcnow(), self.shop, gid, "archive", None, db.jdump(res["product"]), agent_id))
        return res["product"]


def store_for(conn):
    """Real store when credentials exist AND mode is not simulation; otherwise the simulated store."""
    from .. import policy
    real = AdminGraphQL.from_env(conn)
    if real and policy.current_mode(conn) != "simulation":
        return real
    return SimulatedStore(conn)
