"""Export a read-only, self-contained HTML snapshot of the Command Center from the current database.
Usage: COMMERCE_HQ_DB=... python scripts/export_snapshot.py out.html
The snapshot shows exactly what the database holds at export time; no controls work in it."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commerce_hq import api, db  # noqa: E402

DASH = Path(api.__file__).with_name("dashboard")


def main(out):
    snap = {"_generated_at": db.utcnow()}
    for path, fn in [("/api/overview", api.overview), ("/api/agents", api.agents), ("/api/market", api.market),
                     ("/api/opportunities", api.opportunities), ("/api/competitors", api.competitors),
                     ("/api/decisions", api.decisions), ("/api/activity", api.activity), ("/api/health", api.health),
                     ("/api/integrations", api.integrations), ("/api/shopify", api.shopify_view),
                     ("/api/finance", api.finance_view), ("/api/settings", api.settings),
                     ("/api/store", api.store_view), ("/api/operations", api.operations_view), ("/api/launch", api.launch_view)]:
        snap[path] = fn() if path != "/api/activity" else fn(200)
    for o in snap["/api/opportunities"]:
        snap[f"/api/opportunities/{o['id']}"] = api.opportunity(o["id"])
    html = (DASH / "index.html").read_text()
    css = (DASH / "styles.css").read_text()
    js = (DASH / "app.js").read_text()
    data = json.dumps(snap, default=str).replace("</", "<\\/")
    html = html.replace('<link rel="stylesheet" href="/static/styles.css">', f"<style>{css}</style>")
    html = html.replace('<script src="/static/app.js"></script>',
                        f"<script>window.SNAPSHOT={data};</script><script>{js.replace('</', '<\\/')}</script>")
    html = html.replace("<title>Commerce AI HQ</title>", "<title>Commerce AI HQ (snapshot)</title>")
    Path(out).write_text(html, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "snapshot.html")
