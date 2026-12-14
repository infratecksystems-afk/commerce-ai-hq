"""Catalog readiness check: can shoppers, Google and AI shopping agents read our products?

Read-only. Scores a snapshot of Shopify Admin GraphQL data (shop + products) on four pillars and lists
each gap with the fix. Idea and pillar names adapted from the MIT-licensed 40RTY-ai/shopify-admin-skills
"agentic readiness audit" (github.com/40RTY-ai/shopify-admin-skills); this code is our own.

Deliberate differences from that audit:
- No llms.txt check: 2026 log studies found almost no AI crawler requests for it (see
  docs/strategy/OPEN_SOURCE_REVIEW_2026-12-14.md).
- A missing GTIN is never "fixed" by adding one: we have no real barcodes, so the fix is to mark the product
  as having no identifier for Google (operating policy s4 forbids invented GTINs).

Run: python -m commerce_hq.catalog_readiness [snapshot.json]
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

SNAPSHOT = Path(__file__).resolve().parent.parent / "research" / "catalog" / "snapshot-2026-12-14.json"
REQUIRED_POLICIES = ("REFUND_POLICY", "SHIPPING_POLICY", "PRIVACY_POLICY", "TERMS_OF_SERVICE", "CONTACT_INFORMATION")
INTERNAL_TAGS = ("verify-before-launch", "draft", "test", "todo")
MIN_DESCRIPTION_WORDS = 120
SEO_TITLE_MAX = 70
SEO_DESC_RANGE = (70, 160)


def _text(desc_html: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", desc_html or ""))


def _nodes(obj, key: str) -> list:
    v = (obj or {}).get(key) or {}
    return v.get("nodes", v) if isinstance(v, dict) else v


def check_product(p: dict) -> list[dict]:
    """Gaps for one product: dicts with pillar, severity (high/medium/low), issue, fix."""
    gaps: list[dict] = []
    name = p.get("title", "?")

    def gap(pillar, severity, issue, fix):
        gaps.append({"product": name, "pillar": pillar, "severity": severity, "issue": issue, "fix": fix})

    words = len(_text(p.get("descriptionHtml", "")).split())
    if words < MIN_DESCRIPTION_WORDS:
        gap("readable", "medium", f"description has {words} words (< {MIN_DESCRIPTION_WORDS})",
            "add fit, use and care facts that answer buyer questions (no unsourced claims)")
    media = [m for m in _nodes(p, "media") if m.get("mediaContentType", "IMAGE") == "IMAGE"]
    if not media:
        gap("readable", "high", "no product images", "add real supplier or sample photos")
    missing_alt = sum(1 for m in media if not (m.get("alt") or "").strip())
    if missing_alt:
        gap("readable", "medium", f"{missing_alt} of {len(media)} images have no alt text",
            "write alt text that says what the photo shows")
    seo = p.get("seo") or {}
    title = (seo.get("title") or "").strip()
    desc = (seo.get("description") or "").strip()
    if not title:
        gap("readable", "medium", "no SEO title", "set a search title under 70 characters")
    elif len(title) > SEO_TITLE_MAX:
        gap("readable", "low", f"SEO title {len(title)} characters (> {SEO_TITLE_MAX})", "shorten it")
    if not desc:
        gap("readable", "medium", "no meta description", "write a 70-160 character meta description")
    elif not SEO_DESC_RANGE[0] <= len(desc) <= SEO_DESC_RANGE[1]:
        gap("readable", "low", f"meta description {len(desc)} characters", "keep it 70-160 characters")

    if not (p.get("category") or {}).get("fullName"):
        gap("structured", "high", "no Shopify product category",
            "assign the standard category (Google and agents use it to match searches)")
    if not (p.get("productType") or "").strip():
        gap("structured", "low", "no product type", "set a product type")
    variants = _nodes(p, "variants")
    no_sku = [v.get("title", "?") for v in variants if not (v.get("sku") or "").strip()]
    if no_sku:
        gap("structured", "medium", f"variants without SKU: {', '.join(no_sku)}", "give each variant a SKU")

    leaked = [t for t in p.get("tags") or [] if t.lower() in INTERNAL_TAGS]
    if leaked:
        gap("trusted", "low", f"internal tag(s) on a live product: {', '.join(leaked)}",
            "remove once facts are checked (planned after the sample, docs/MAIN_PLAN.md step 4); "
            "tags show in the public products.json feed")
    return gaps


def check_shop(shop: dict) -> list[dict]:
    have = {pol.get("type") for pol in (shop or {}).get("shopPolicies") or []}
    return [{"product": "(store)", "pillar": "trusted", "severity": "high",
             "issue": f"missing policy: {t}", "fix": "publish it in Settings > Policies with the real terms"}
            for t in REQUIRED_POLICIES if t not in have]


def audit(snapshot: dict) -> dict:
    """Score 0-100: start at 100, minus 15 per high, 7 per medium, 2 per low gap (floor 0)."""
    data = snapshot.get("data", snapshot)
    products = _nodes(data, "products")
    gaps = check_shop(data.get("shop", {}))
    for p in products:
        if p.get("status", "ACTIVE") == "ACTIVE":
            gaps.extend(check_product(p))
    weights = {"high": 15, "medium": 7, "low": 2}
    score = max(0, 100 - sum(weights[g["severity"]] for g in gaps))
    order = {"high": 0, "medium": 1, "low": 2}
    return {"score": score, "products_checked": sum(1 for p in products if p.get("status", "ACTIVE") == "ACTIVE"),
            "gaps": sorted(gaps, key=lambda g: order[g["severity"]]),
            "source": snapshot.get("_source", "unknown")}


def report(result: dict) -> str:
    lines = [f"Catalog readiness: {result['score']}/100 ({result['products_checked']} live products)",
             f"Source: {result['source']}"]
    if not result["gaps"]:
        lines.append("No gaps found.")
    for g in result["gaps"]:
        lines.append(f"- [{g['severity']}] {g['product']}: {g['issue']} -> {g['fix']}")
    return "\n".join(lines)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else SNAPSHOT
    print(report(audit(json.loads(path.read_text()))))
