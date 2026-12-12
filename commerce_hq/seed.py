"""Idempotent first-run setup: owner defaults, agent registry, schedule, capability matrix, starter watchlist.
Seeding never overwrites a value the owner has changed."""
from __future__ import annotations

from . import ai_gateway, db, scoring
from .agents import REGISTRY
from .agents.finance import DEFAULT_THRESHOLDS

DEFAULT_SETTINGS = {
    "mode": "development",
    "emergency_stop": False,
    "commercial_launch_authorized": False,
    "financial_limits": DEFAULT_THRESHOLDS,
    "scoring_weights": scoring.DEFAULT_WEIGHTS,
    "category_restrictions": ["weapons", "drugs", "supplements", "medical devices", "baby car seats", "adult",
                              "tobacco and vaping", "counterfeit or branded replicas"],
    "ai_policy": ai_gateway.DEFAULT_AI_POLICY,
    "autopilot_allowlist": [],
    "research_frequency_minutes": 180,
}

# (job, agent, task, every_minutes). Cadence follows the brief, adjusted for source limits (pageviews are monthly).
SCHEDULE = [
    ("master_dispatch", "master", "dispatch_schedule", 5),
    ("health_check", "master", "health_check", 15),
    ("advance_pipeline", "master", "advance_pipeline", 360),
    ("demand_scan", "market_intel", "scan_demand", 1440),     # source updates monthly; daily is plenty
    ("rank", "decision", "rank_opportunities", 360),
    ("catalog_sync", "shopify", "sync_catalog", 60),
    ("capability_check", "shopify", "capability_check", 1440),
    ("executive_report", "master", "executive_report", 1440),
    ("store_sync", "shopify", "sync_store", 60),
    ("catalog_audit", "product_manager", "audit_catalog", 360),
    ("price_check", "pricing", "check_prices", 360),
    ("order_scan", "orders", "scan_orders", 30),
]

CAPABILITIES = [
    ("wikimedia_pageviews", "monthly_demand_proxy", "implemented_untested",
     "Official API, no key. Not reachable from the build sandbox; tested with recorded API shape only."),
    ("public_web", "jsonld_product_prices", "implemented_untested", "robots.txt-aware fetch of schema.org Product data."),
    ("google_trends", "search_interest", "unavailable",
     "No official public API for automated pulls; exports can be imported with source links (import_signals)."),
    ("tiktok_creative_center", "trends", "unavailable", "No official API for this use; manual research only."),
    ("meta_ad_library", "ads_search", "blocked", "Official API needs a Meta developer app + identity verification."),
    ("reddit", "discussions", "blocked", "Official API requires an approved app/credentials."),
    ("amazon", "product_data", "blocked", "Product Advertising API requires an Associates account with sales."),
    ("shopify_admin_graphql", "read_products", "tested", "Live on wnejeq-hg 2026-12-12 (scripts/shopify_live_check.py --draft-test)."),
    ("shopify_admin_graphql", "create_draft_product", "tested", "Live on wnejeq-hg 2026-12-12 (scripts/shopify_live_check.py --draft-test)."),
    ("shopify_admin_graphql", "archive_product", "tested", "Live on wnejeq-hg 2026-12-12 (scripts/shopify_live_check.py --draft-test)."),
    ("shopify_simulated", "read/create_draft/archive", "simulated", "Local simulated store; every row labelled SIMULATED."),
    ("cj_dropshipping", "supplier_api", "blocked", "Account + API key needed; not evaluated yet."),
    ("telegram", "command_center", "implemented_untested", "Bot code + tests done (commerce_hq/telegram.py). Needs TELEGRAM_BOT_TOKEN and TELEGRAM_OWNER_CHAT_ID in the environment, and api.telegram.org on the network allowlist."),
    ("shopify_admin_graphql", "store_state_read", "implemented_untested", "Query validated against the live schema via the Shopify connector 2026-12-12; the Python client path is not run live from a build session (store host not allowed there)."),
    ("shopify_admin_graphql", "variant_price_update", "implemented_untested", "Approval-gated; only tested with a mock transport."),
    ("anthropic", "ai_gateway", "implemented_untested", "AI disabled by policy; needs ANTHROPIC_API_KEY in the worker."),
]

# Starter watchlist across categories. Wikipedia article titles are only the lookup key for a public demand proxy.
WATCHLIST = [
    ("Portable power station", "Outdoor & energy", "Portable power station"),
    ("Solar panel (portable)", "Outdoor & energy", "Solar panel"),
    ("Electric bicycle", "Mobility", "Electric bicycle"),
    ("Electric scooter", "Mobility", "Motorized scooter"),
    ("Dash cam", "Automotive accessories", "Dashcam"),
    ("Jump starter", "Automotive accessories", "Jump start (vehicle)"),
    ("Smart lock", "Smart home", "Smart lock"),
    ("Robot vacuum", "Smart home", "Robotic vacuum cleaner"),
    ("Air purifier", "Home", "Air purifier"),
    ("Air fryer", "Kitchen", "Air fryer"),
    ("Standing desk", "Office", "Standing desk"),
    ("Ergonomic keyboard", "Office", "Ergonomic keyboard"),
    ("Mechanical keyboard", "Tech accessories", "Mechanical keyboard"),
    ("USB-C hub", "Tech accessories", "USB-C"),
    ("GaN charger", "Tech accessories", "Gallium nitride"),
    ("Bluetooth tracker", "Tech accessories", "Bluetooth tracker"),
    ("Smart ring", "Wearables", "Smart ring"),
    ("Massage gun", "Fitness", "Percussive massage"),
    ("Walking pad (under-desk treadmill)", "Fitness", "Treadmill desk"),
    ("Kettlebell", "Fitness", "Kettlebell"),
    ("Pet camera", "Pet", "Pet camera"),
    ("Automatic pet feeder", "Pet", "Automatic pet feeder"),
    ("GPS pet tracker", "Pet", "GPS tracking unit"),
    ("Camping stove", "Outdoor", "Portable stove"),
    ("Packing cube", "Travel", "Packing cube"),
    ("Travel adapter", "Travel", "Travel adapter"),
    ("Label maker", "Home organization", "Label printer"),
    ("Cordless drill", "Tools", "Drill"),
    ("Laser level", "Tools", "Laser level"),
    ("Thermal camera (handheld)", "Professional tools", "Thermographic camera"),
    ("Sous vide", "Kitchen", "Sous vide"),
    ("Water flosser", "Personal care", "Oral irrigator"),
]


def seed(conn) -> None:
    now = db.utcnow()
    for k, v in DEFAULT_SETTINGS.items():
        conn.execute("INSERT OR IGNORE INTO settings(key,value,updated_at,updated_by) VALUES (?,?,?,'seed')", (k, db.jdump(v), now))
    for spec in REGISTRY.values():
        conn.execute("INSERT OR IGNORE INTO agents(id,name,number,reports_to) VALUES (?,?,?,?)",
                     (spec.id, spec.name, spec.number, spec.reports_to))
        conn.execute("UPDATE agents SET name=?, number=?, reports_to=? WHERE id=?", (spec.name, spec.number, spec.reports_to, spec.id))
    for job, agent, task, every in SCHEDULE:
        conn.execute("INSERT OR IGNORE INTO schedule(job,agent_id,task_type,every_minutes) VALUES (?,?,?,?)", (job, agent, task, every))
    for integ, cap, status, notes in CAPABILITIES:
        conn.execute("INSERT OR IGNORE INTO integrations(integration,capability,status,notes,checked_at) VALUES (?,?,?,?,?)",
                     (integ, cap, status, notes, now))
    for topic, cat, article in WATCHLIST:
        conn.execute("INSERT OR IGNORE INTO watchlist(topic,category,wiki_article,added_by,added_at) VALUES (?,?,?,'seed',?)",
                     (topic, cat, article, now))
