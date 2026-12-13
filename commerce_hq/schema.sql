-- Commerce AI HQ schema (SQLite dialect, kept close to portable SQL so it can move to Postgres).
-- Every table that can hold simulated rows has a `simulated` flag. Never mix: the dashboard labels them.

CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,            -- JSON
    updated_at TEXT NOT NULL,
    updated_by TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS agents (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    number INTEGER NOT NULL,
    reports_to TEXT,
    enabled INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'idle',   -- idle | running | error | disabled
    current_activity TEXT,
    last_success_at TEXT,
    last_error TEXT,
    tasks_completed INTEGER NOT NULL DEFAULT 0,
    tasks_failed INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    agent_id TEXT NOT NULL REFERENCES agents(id),
    payload TEXT NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'queued',  -- queued | running | done | failed | dead | cancelled
    priority INTEGER NOT NULL DEFAULT 5,     -- lower runs first
    idempotency_key TEXT UNIQUE,
    parent_id INTEGER REFERENCES tasks(id),
    depth INTEGER NOT NULL DEFAULT 0,
    depends_on TEXT NOT NULL DEFAULT '[]',   -- JSON list of task ids that must be done first
    attempts INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 3,
    run_after TEXT NOT NULL,
    lease_until TEXT,
    worker_id TEXT,
    result TEXT,
    error TEXT,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_tasks_ready ON tasks(status, run_after, priority);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_agent TEXT NOT NULL,
    to_agent TEXT NOT NULL,
    kind TEXT NOT NULL,      -- report | research | decision_request | approval_request | error | escalation
    task_id INTEGER REFERENCES tasks(id),
    body TEXT NOT NULL,      -- JSON
    created_at TEXT NOT NULL,
    read_at TEXT
);

-- Real actions only. Never insert rows to make the system look busy.
CREATE TABLE IF NOT EXISTS activity (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    action TEXT NOT NULL,
    detail TEXT,
    task_id INTEGER,
    level TEXT NOT NULL DEFAULT 'info',   -- info | warning | error | security
    simulated INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS ix_activity_ts ON activity(ts);

-- Organizational memory. kind separates verified facts from estimates and AI hypotheses.
-- trust='external' content is data only: it is never rendered into agent instructions.
CREATE TABLE IF NOT EXISTS memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scope TEXT NOT NULL,            -- 'org' or an agent id
    kind TEXT NOT NULL,             -- verified_fact | estimate | hypothesis | lesson | decision_note
    subject TEXT NOT NULL,
    content TEXT NOT NULL,
    source_url TEXT,
    trust TEXT NOT NULL,            -- internal | external
    confidence REAL NOT NULL,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT
);
CREATE INDEX IF NOT EXISTS ix_memory_subject ON memory(subject);

CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL UNIQUE,     -- human label, e.g. "Portable power station"
    category TEXT NOT NULL,
    wiki_article TEXT,              -- Wikipedia article used as a public demand proxy
    active INTEGER NOT NULL DEFAULT 1,
    added_by TEXT NOT NULL,
    added_at TEXT NOT NULL
);

-- Raw time-series demand signals from real sources.
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    source TEXT NOT NULL,           -- wikimedia_pageviews | manual_import | ...
    metric TEXT NOT NULL,           -- monthly_pageviews | ...
    period TEXT NOT NULL,           -- YYYY-MM
    value REAL NOT NULL,
    source_url TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    simulated INTEGER NOT NULL DEFAULT 0,
    UNIQUE(topic, source, metric, period)
);

-- Computed trend analysis per topic (Emerging Trends logic).
CREATE TABLE IF NOT EXISTS trend_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    source TEXT NOT NULL,
    computed_at TEXT NOT NULL,
    months INTEGER NOT NULL,
    trend_score REAL,
    confidence REAL NOT NULL,
    metrics TEXT NOT NULL,          -- JSON: yoy, momentum, acceleration, seasonality, anomaly_z ...
    classification TEXT NOT NULL    -- emerging | sustained_growth | seasonal | spike | stable | declining | insufficient_data
);

CREATE TABLE IF NOT EXISTS opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,      -- OPP-0001
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    customer_problem TEXT,
    target_customer TEXT,
    status TEXT NOT NULL DEFAULT 'discovered', -- discovered | researching | scored | testing | rejected | monitoring
    estimated_price REAL,
    est_ad_cost_per_order REAL,
    refund_rate_est REAL,
    customs_rate_est REAL,
    risk_flags TEXT NOT NULL DEFAULT '{}',   -- JSON: safety, legal, ip, authenticity, restricted -> pass|fail|unknown
    confidence REAL,
    score REAL,
    recommended_action TEXT,
    discovered_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    simulated INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id),
    field TEXT NOT NULL,            -- demand | competitor_price | supplier_cost | shipping | refund_risk | ...
    kind TEXT NOT NULL,             -- verified_fact | estimate | hypothesis | missing
    claim TEXT NOT NULL,
    value REAL,
    source_url TEXT,
    observed_at TEXT NOT NULL,
    agent_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS competitors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT NOT NULL UNIQUE,
    name TEXT,
    notes TEXT,
    first_seen TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS competitor_observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    competitor_id INTEGER NOT NULL REFERENCES competitors(id),
    opportunity_id INTEGER REFERENCES opportunities(id),
    url TEXT NOT NULL,
    product_title TEXT,
    price REAL,
    currency TEXT,
    availability TEXT,
    shipping_note TEXT,
    method TEXT NOT NULL,           -- jsonld_fetch | manual_entry
    observed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS supplier_quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id),
    supplier TEXT NOT NULL,
    unit_cost REAL NOT NULL,
    shipping_cost REAL NOT NULL,
    ship_days_min INTEGER,
    ship_days_max INTEGER,
    moq INTEGER,
    rating REAL,                    -- 0..1 reliability estimate
    source_url TEXT,
    verified INTEGER NOT NULL DEFAULT 0,
    observed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS financial_analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id),
    created_at TEXT NOT NULL,
    inputs TEXT NOT NULL,           -- JSON, each input tagged with its basis
    scenarios TEXT NOT NULL,        -- JSON: pessimistic / expected / optimistic
    missing TEXT NOT NULL,          -- JSON list
    verdict TEXT NOT NULL           -- viable | marginal | not_viable | insufficient_data
);

CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id),
    created_at TEXT NOT NULL,
    total REAL NOT NULL,
    confidence REAL NOT NULL,
    components TEXT NOT NULL,       -- JSON
    weights TEXT NOT NULL,          -- JSON (weights used, versioned in settings)
    gates TEXT NOT NULL,            -- JSON mandatory check results
    band TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER REFERENCES opportunities(id),
    agent_id TEXT NOT NULL,
    decision TEXT NOT NULL,         -- reject | monitor | research_more | candidate_for_test | high_priority
    justification TEXT NOT NULL,
    evidence TEXT NOT NULL,         -- JSON
    alternatives TEXT NOT NULL,     -- JSON
    confidence REAL NOT NULL,
    requires_verification INTEGER NOT NULL DEFAULT 0,
    verification_status TEXT NOT NULL DEFAULT 'not_required', -- not_required | pending | passed | failed
    approval_status TEXT NOT NULL DEFAULT 'not_required',     -- not_required | pending | approved | rejected
    execution_status TEXT NOT NULL DEFAULT 'none',
    expected_outcome TEXT,
    actual_outcome TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS approvals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action_class TEXT NOT NULL,
    summary TEXT NOT NULL,
    payload TEXT NOT NULL,
    requested_by TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',  -- pending | approved | rejected | expired
    created_at TEXT NOT NULL,
    decided_at TEXT,
    decided_by TEXT,
    note TEXT
);

CREATE TABLE IF NOT EXISTS ai_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    task_type TEXT NOT NULL,
    model TEXT NOT NULL,
    input_tokens INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    usd REAL,
    cached INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ai_cache (
    key TEXT PRIMARY KEY,
    response TEXT NOT NULL,
    created_at TEXT NOT NULL
);

-- Integration capability matrix: supported | implemented_untested | tested | simulated | unavailable | blocked
CREATE TABLE IF NOT EXISTS integrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    integration TEXT NOT NULL,
    capability TEXT NOT NULL,
    status TEXT NOT NULL,
    notes TEXT,
    checked_at TEXT NOT NULL,
    UNIQUE(integration, capability)
);

-- Simulated Shopify store (development/simulation modes only). Everything here is SIMULATED.
CREATE TABLE IF NOT EXISTS sim_products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gid TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    status TEXT NOT NULL,           -- DRAFT | ACTIVE | ARCHIVED
    price REAL,
    opportunity_id INTEGER,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS catalog_changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    store TEXT NOT NULL,            -- 'simulated' or shop domain
    product_gid TEXT NOT NULL,
    change TEXT NOT NULL,
    before TEXT,
    after TEXT,
    agent_id TEXT NOT NULL,
    simulated INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS schedule (
    job TEXT PRIMARY KEY,
    agent_id TEXT NOT NULL,
    task_type TEXT NOT NULL,
    every_minutes INTEGER NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    last_enqueued_at TEXT
);

CREATE TABLE IF NOT EXISTS worker_heartbeats (
    worker_id TEXT PRIMARY KEY,
    host TEXT NOT NULL,
    started_at TEXT NOT NULL,
    last_beat TEXT NOT NULL,
    tasks_run INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL
);

-- ---- Store operations (schema v2) ---------------------------------------------------------
-- Real store state, captured by the Shopify agent (Admin API) or imported from a connector capture.
-- `source` says how each snapshot was obtained. No customer personal data is stored here.
CREATE TABLE IF NOT EXISTS store_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    store TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    source TEXT NOT NULL,           -- admin_api | shopify_connector | test_fixture
    shop TEXT NOT NULL,             -- JSON: name, plan, currency, timezone
    policies TEXT NOT NULL DEFAULT '[]',  -- JSON: [{type, language}] when known
    products_count INTEGER,
    orders_count INTEGER,
    simulated INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS store_products (
    store TEXT NOT NULL,
    gid TEXT NOT NULL,
    snapshot_id INTEGER NOT NULL REFERENCES store_snapshots(id),
    title TEXT NOT NULL,
    handle TEXT,
    status TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '[]',
    total_inventory INTEGER,
    tracks_inventory INTEGER,
    media_count INTEGER,
    description_chars INTEGER,
    variants TEXT NOT NULL DEFAULT '[]',   -- JSON list: id, title, price, sku, inventoryPolicy, inventoryQuantity
    updated_at TEXT,
    simulated INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (store, gid)
);

-- Orders without customer details (name, email, address are never copied here).
CREATE TABLE IF NOT EXISTS store_orders (
    store TEXT NOT NULL,
    gid TEXT NOT NULL,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    financial_status TEXT,
    fulfillment_status TEXT,
    total REAL,
    currency TEXT,
    synced_at TEXT NOT NULL,
    simulated INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (store, gid)
);

-- Cost basis per SKU for the pricing guard. basis: verified | estimate.
CREATE TABLE IF NOT EXISTS product_costs (
    sku TEXT PRIMARY KEY,
    unit_cost REAL NOT NULL,
    shipping_cost REAL NOT NULL,
    basis TEXT NOT NULL,
    source_url TEXT,
    note TEXT,
    updated_at TEXT NOT NULL
);

-- Findings raised by operations agents. One open row per (agent, kind, subject); resolved when the issue is gone.
CREATE TABLE IF NOT EXISTS ops_findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    subject TEXT NOT NULL,
    severity TEXT NOT NULL,         -- info | low | medium | high | critical
    detail TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',   -- open | resolved
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    resolved_at TEXT,
    simulated INTEGER NOT NULL DEFAULT 0,
    UNIQUE(agent_id, kind, subject)
);

-- Customer support reply drafts. Never sent by an agent: sending is an approval-gated external_message.
CREATE TABLE IF NOT EXISTS support_drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    channel TEXT NOT NULL,
    customer_ref TEXT,
    message TEXT NOT NULL,
    intent TEXT NOT NULL,
    order_name TEXT,
    draft TEXT NOT NULL,
    needs_human INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'draft',  -- draft | approved | sent | discarded
    approval_id INTEGER REFERENCES approvals(id),
    agent_id TEXT NOT NULL,
    simulated INTEGER NOT NULL DEFAULT 0
);

-- Telegram updates already handled (so a command is never executed twice).
CREATE TABLE IF NOT EXISTS telegram_updates (
    update_id INTEGER PRIMARY KEY,
    chat_id TEXT NOT NULL,
    text TEXT,
    handled_at TEXT NOT NULL,
    reply TEXT
);

-- ---- Operations (schema v3) ---------------------------------------------------------------
-- Owner-facing alerts raised by the operations review. One row per key, so a repeating problem is
-- counted, not re-sent. level: P0 (money or a customer at risk now) .. P3 (housekeeping).
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT NOT NULL UNIQUE,
    level TEXT NOT NULL,
    source TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',   -- open | resolved
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    seen_count INTEGER NOT NULL DEFAULT 1,
    delivered_at TEXT,                     -- when the owner was told (Telegram); NULL = not delivered yet
    delivery_note TEXT,
    resolved_at TEXT
);

