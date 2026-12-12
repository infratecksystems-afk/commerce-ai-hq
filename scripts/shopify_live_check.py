"""Read-only live check of the Shopify connector. Never writes to the store and never prints the secret.
Usage: python scripts/shopify_live_check.py [--json out.json]
Steps: 1) environment variables present  2) client credentials token  3) shop info  4) read products.
Exit code 0 only when every step passed."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commerce_hq.connectors.shopify import AdminGraphQL, ShopifyError  # noqa: E402

VARS = ("SHOPIFY_SHOP", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET")


def run(env=os.environ, transport=None) -> dict:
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
    out["ok"] = True
    return out


if __name__ == "__main__":
    res = run()
    for st in res["steps"]:
        print(f"[{st['status']}] {st['step']}: {st['detail']}")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(res, indent=2))
    sys.exit(0 if res["ok"] else 1)
