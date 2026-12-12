"""Read-only live check of the Shopify connector. Never writes to the store and never prints the secret.
Usage: python scripts/shopify_live_check.py [--json out.json] [--draft-test]
Steps: 1) environment variables present  2) client credentials token  3) shop info  4) read products
       5) read orders / publications (counts only).
--draft-test adds: create one DRAFT product titled "[TEST] Commerce AI HQ draft check - safe to delete", read it
back, archive it, then delete it. Drafts are never visible to shoppers; nothing is published or priced.
Exit code 0 only when every step passed."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commerce_hq.connectors.shopify import PRODUCT_ARCHIVE, PRODUCT_CREATE, AdminGraphQL, ShopifyError  # noqa: E402

VARS = ("SHOPIFY_SHOP", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET")


TEST_TITLE = "[TEST] Commerce AI HQ draft check - safe to delete"
EXTRA_READS = """query { ordersCount { count } publications(first: 10) { nodes { name } } }"""
PRODUCT_READ = """query P($id: ID!) { product(id: $id) { id title status } }"""
PRODUCT_DELETE = """mutation D($input: ProductDeleteInput!) { productDelete(input: $input) { deletedProductId userErrors { field message } } }"""


def run(env=os.environ, transport=None, draft_test=False) -> dict:
    out = {"steps": [], "ok": False}

    def step(name, status, detail=""):
        out["steps"].append({"step": name, "status": status, "detail": detail})
        return status == "passed"

    missing = [v for v in VARS if not env.get(v)]
    if not step("environment variables", "blocked" if missing else "passed",
                f"missing: {', '.join(missing)}" if missing else "all three present"):
        return out
    s = AdminGraphQL(None, env["SHOPIFY_SHOP"], env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"], transport)
    out["shop"] = s.shop
    try:
        s.token()
        step("client credentials token", "passed", "token received (not shown)")
    except (ShopifyError, Exception) as e:  # network errors included
        step("client credentials token", "failed", str(e)[:400])
        return out
    try:
        info = s.shop_info()
        step("shop info", "passed", json.dumps(info)[:400])
    except Exception as e:
        step("shop info", "failed", str(e)[:400])
        return out
    try:
        prods = s.list_products(5)
        step("read products", "passed", f"{len(prods)} returned (first 5 by update time)")
        out["products"] = prods
    except Exception as e:
        step("read products", "failed", str(e)[:400])
        return out
    try:
        extra = s.graphql(EXTRA_READS, {})
        step("read orders / publications", "passed",
             f"orders: {extra['ordersCount']['count']}, sales channels: "
             f"{[n['name'] for n in extra['publications']['nodes']]}")
    except Exception as e:
        step("read orders / publications", "failed", str(e)[:400])
        return out
    if draft_test:
        gid = None
        try:
            p = s.graphql(PRODUCT_CREATE, {"product": {"title": TEST_TITLE, "status": "DRAFT"}})["productCreate"]
            if p["userErrors"]:
                raise ShopifyError(str(p["userErrors"]))
            gid = p["product"]["id"]
            step("create draft product", "passed", f"{gid} status {p['product']['status']}")
            back = s.graphql(PRODUCT_READ, {"id": gid})["product"]
            step("read draft back", "passed" if back and back["status"] == "DRAFT" else "failed", json.dumps(back))
            a = s.graphql(PRODUCT_ARCHIVE, {"product": {"id": gid, "status": "ARCHIVED"}})["productUpdate"]
            step("archive draft", "failed" if a["userErrors"] else "passed", json.dumps(a)[:300])
        except Exception as e:
            step("draft test", "failed", str(e)[:400])
        finally:
            if gid:
                try:
                    d = s.graphql(PRODUCT_DELETE, {"input": {"id": gid}})["productDelete"]
                    step("delete test product", "failed" if d["userErrors"] else "passed", json.dumps(d)[:300])
                except Exception as e:
                    step("delete test product", "failed", f"{e}"[:300] + f" (remove {gid} by hand)")
        if any(st["status"] != "passed" for st in out["steps"]):
            return out
    out["ok"] = True
    return out


if __name__ == "__main__":
    res = run(draft_test="--draft-test" in sys.argv)
    for st in res["steps"]:
        print(f"[{st['status']}] {st['step']}: {st['detail']}")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(res, indent=2))
    sys.exit(0 if res["ok"] else 1)
