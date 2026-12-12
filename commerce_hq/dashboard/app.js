/* Commerce AI HQ Command Center. Plain JS, no build step.
   Data comes from the API, or from window.SNAPSHOT when exported as a static read-only snapshot. */
const SECTIONS = [
  ["Command", [["overview", "Overview"], ["agents", "AI Agents"], ["activity", "Live Activity"], ["health", "System Health"]]],
  ["Research", [["market", "Market Intelligence"], ["opportunities", "Product Opportunities"], ["competitors", "Competitors"], ["decisions", "AI Decisions"]]],
  ["Operations", [["shopify", "Shopify Stores"], ["finance", "Financial Intelligence"], ["later", "Orders, Support, Marketing"]]],
  ["Owner", [["controls", "Settings & Controls"]]],
];
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt$ = (v) => (v == null ? "—" : "$" + Number(v).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
const pct = (v) => (v == null ? "—" : (v * 100).toFixed(0) + "%");
const when = (t) => (t ? new Date(t).toLocaleString() : "—");
const SNAP = window.SNAPSHOT || null;
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage unavailable */ } } };

async function api(path, opts) {
  if (SNAP) {
    if (opts) throw new Error("This is a read-only snapshot. Controls work on the live Command Center.");
    const key = path.split("?")[0];
    if (!(key in SNAP)) throw new Error("not in snapshot: " + key);
    return SNAP[key];
  }
  const headers = { "Content-Type": "application/json" };
  const tok = store.get("ownerToken");
  if (tok) headers.Authorization = "Bearer " + tok;
  const r = await fetch(path, { headers, ...(opts || {}) });
  if (!r.ok) throw new Error(`${r.status} ${(await r.text()).slice(0, 200)}`);
  return r.json();
}

function badge(text, kind) { return `<span class="badge b-${kind}">${esc(text)}</span>`; }
function statusBadge(s) {
  const m = { ok: "good", tested: "good", passed: "good", done: "good", idle: "good", viable: "good", approved: "good",
    degraded: "warn", implemented_untested: "warn", pending: "warn", marginal: "warn", queued: "warn", running: "accent", research_more: "warn",
    critical: "bad", blocked: "bad", failed: "bad", dead: "bad", error: "bad", not_viable: "bad", reject: "bad", rejected: "bad",
    simulated: "sim", unavailable: "muted", insufficient_data: "muted", planned: "muted", not_required: "muted", monitor: "muted",
    candidate_for_test: "good", high_priority: "good" };
  return badge(String(s ?? "—").replaceAll("_", " "), m[s] || "muted");
}
function table(cols, rows, empty = "Nothing recorded yet.") {
  if (!rows || !rows.length) return `<div class="empty">${esc(empty)}</div>`;
  return `<div class="table-wrap"><table><thead><tr>${cols.map((c) => `<th class="${c.num ? "num" : ""}">${esc(c.h)}</th>`).join("")}</tr></thead><tbody>${
    rows.map((r) => `<tr>${cols.map((c) => `<td class="${c.num ? "num" : ""}">${c.f ? c.f(r) : esc(r[c.k])}</td>`).join("")}</tr>`).join("")
  }</tbody></table></div>`;
}
function tile(label, value, note = "") {
  return `<div class="card tile"><div class="label">${esc(label)}</div><div class="value">${value}</div>${note ? `<div class="note">${esc(note)}</div>` : ""}</div>`;
}
function spark(series, w = 160, h = 36) {
  if (!series || series.length < 2) return `<span class="muted">no data</span>`;
  const vals = series.map((p) => p.value), min = Math.min(...vals), max = Math.max(...vals);
  const x = (i) => 2 + (i * (w - 4)) / (series.length - 1);
  const y = (v) => h - 4 - ((v - min) / (max - min || 1)) * (h - 8);
  const d = series.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.value).toFixed(1)}`).join("");
  const hits = series.map((p, i) => `<rect class="hit" x="${(x(i) - (w / series.length) / 2).toFixed(1)}" y="0" width="${(w / series.length).toFixed(1)}" height="${h}" data-tip="${esc(p.period)}: ${Math.round(p.value).toLocaleString()} views"></rect>`).join("");
  const last = series[series.length - 1];
  return `<svg class="spark" width="${w}" height="${h}" role="img" aria-label="Monthly series, latest ${esc(last.period)} ${Math.round(last.value)}"><path d="${d}"/><circle class="dot" cx="${x(series.length - 1)}" cy="${y(last.value)}" r="4"/>${hits}</svg>`;
}
function scoreBar(v) {
  if (v == null) return `<span class="muted">not scored</span>`;
  return `<div class="row" style="gap:8px"><div class="bar" style="width:90px"><span style="width:${Math.max(0, Math.min(100, v))}%"></span></div><b>${Number(v).toFixed(0)}</b></div>`;
}

const VIEWS = {
  async overview() {
    const o = await api("/api/overview");
    const alerts = o.alerts.map((a) => `<div class="alert ${o.health === "critical" ? "crit" : ""}">${esc(a)}</div>`).join("");
    return `${alerts}
      <div class="grid">
        ${tile("Total revenue (actual)", fmt$(o.revenue_actual), "No live store yet")}
        ${tile("Net profit (actual)", fmt$(o.net_profit_actual), "Real zero, not simulated")}
        ${tile("Orders today", o.orders_today)}
        ${tile("Active products", o.active_products)}
        ${tile("Opportunities researched", o.opportunities)}
        ${tile("Suppliers quoted", o.suppliers_quoted)}
        ${tile("AI spend this month", fmt$(o.ai_spend.month_usd), `${o.ai_spend.month_calls} model calls`)}
        ${tile("Pending approvals", o.pending_approvals)}
        ${tile("Operational agents", o.operational_agents, `${o.planned_agents} more planned`)}
        ${tile("System health", statusBadge(o.health))}
      </div>
      <div class="grid two" style="margin-top:16px">
        <div class="card"><h2>Recent decisions</h2>${table([
          { h: "Opportunity", f: (r) => `${esc(r.code)} ${esc(r.product_name)}` }, { h: "Decision", f: (r) => statusBadge(r.decision) },
          { h: "Confidence", num: true, f: (r) => pct(r.confidence) }, { h: "QA", f: (r) => statusBadge(r.verification_status) }], o.recent_decisions, "No decisions yet.")}</div>
        <div class="card"><h2>Task queue</h2>${table([{ h: "State", k: "s" }, { h: "Tasks", k: "n", num: true }],
          Object.entries(o.queue).map(([s, n]) => ({ s, n })))}<p class="muted">${esc(o.money_note)}</p></div>
      </div>`;
  },

  async agents() {
    const a = await api("/api/agents");
    const cards = a.operational.map((g) => `<div class="card">
      <div class="row" style="justify-content:space-between"><h2>${g.number}. ${esc(g.name)}</h2>${g.enabled ? statusBadge(g.status) : badge("disabled", "bad")}</div>
      <p class="muted" style="margin-top:0">${esc(g.mission)}</p>
      <div class="kv">
        <div>Current activity</div><div>${esc(g.current_activity || "—")}</div>
        <div>Last success</div><div>${when(g.last_success_at)}</div>
        <div>Tasks done / failed / pending</div><div>${g.tasks_completed} / ${g.tasks_failed} / ${g.pending_tasks}</div>
        <div>Model</div><div>${esc(g.model)}</div>
        <div>Permissions</div><div>${g.permissions.map((p) => `<code>${esc(p)}</code>`).join(" ")}</div>
        <div>Workflows</div><div>${Object.keys(g.workflows).map((w) => `<code>${esc(w)}</code>`).join(" ")}</div>
        ${g.last_error ? `<div>Last error</div><div class="b-bad">${esc(g.last_error.slice(0, 200))}</div>` : ""}
      </div>
      <details><summary>Responsibilities, KPIs, limits</summary>
        <b>Responsibilities</b><ul class="plain">${g.responsibilities.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
        <b>KPIs</b><ul class="plain">${g.kpis.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
        <b>Limits</b><ul class="plain">${g.limits.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
      </details></div>`).join("");
    return `<div class="grid two">${cards}</div>
      <div class="card" style="margin-top:16px"><h2>Planned agents (not operational, no workflows yet)</h2>
      ${table([{ h: "#", k: "number", num: true }, { h: "Agent", k: "name" }, { h: "Status", f: (r) => statusBadge(r.status) }, { h: "When / note", k: "note" }], a.planned)}</div>`;
  },

  async market() {
    const m = await api("/api/market");
    return `<div class="card"><h2>Demand trends (Wikipedia pageviews: public interest proxy, not sales)</h2>
      ${table([{ h: "Topic", k: "topic" }, { h: "Class", f: (r) => statusBadge(r.classification) },
        { h: "Trend score", f: (r) => scoreBar(r.trend_score) }, { h: "Confidence", num: true, f: (r) => pct(r.confidence) },
        { h: "YoY", num: true, f: (r) => pct(r.metrics.yoy_growth) }, { h: "Last 36 months", f: (r) => spark(r.series) },
        { h: "Updated", f: (r) => when(r.computed_at) }], m.trends, "No demand data collected yet. The scan runs daily once the worker can reach the Wikimedia API.")}</div>
      <div class="card" style="margin-top:16px"><h2>Watchlist (${m.watchlist.length} topics)</h2>
      ${table([{ h: "Topic", k: "topic" }, { h: "Category", k: "category" }, { h: "Source key", k: "wiki_article" }, { h: "Active", f: (r) => (r.active ? "yes" : "no") }], m.watchlist)}</div>`;
  },

  async opportunities() {
    const rows = await api("/api/opportunities");
    return `<div class="card"><h2>Product opportunities</h2>
      ${table([{ h: "ID", k: "code" }, { h: "Product", f: (r) => `<a href="#opp/${r.id}">${esc(r.product_name)}</a>${r.simulated ? " " + badge("SIMULATED", "sim") : ""}` },
        { h: "Category", k: "category" }, { h: "Score", f: (r) => scoreBar(r.score) }, { h: "Confidence", num: true, f: (r) => pct(r.confidence) },
        { h: "Recommended", f: (r) => statusBadge(r.recommended_action) }, { h: "Status", f: (r) => statusBadge(r.status) }], rows,
        "No opportunities yet. They appear when market scans or research imports find candidates.")}</div>`;
  },

  async opp(id) {
    const d = await api(`/api/opportunities/${id}`);
    const o = d.opportunity, f = d.finance, s = d.score;
    const scen = f && f.scenarios && Object.keys(f.scenarios).length ? table([{ h: "Scenario", k: "name" }, { h: "Price", num: true, f: (r) => fmt$(r.price) },
      { h: "Landed cost", num: true, f: (r) => fmt$(r.landed_cost) }, { h: "Fees", num: true, f: (r) => fmt$(r.payment_fees) },
      { h: "Refund reserve", num: true, f: (r) => fmt$(r.refund_reserve) }, { h: "CAC", num: true, f: (r) => fmt$(r.cac) },
      { h: "Contribution", num: true, f: (r) => fmt$(r.contribution) }, { h: "Break-even CAC", num: true, f: (r) => fmt$(r.break_even_cac) }],
      Object.entries(f.scenarios).map(([name, v]) => ({ name, ...v }))) : `<div class="empty">No financial analysis yet${f ? ": missing " + esc((f.missing || []).join(", ")) : ""}.</div>`;
    return `<p><a href="#opportunities">← All opportunities</a></p>
      <div class="grid two">
        <div class="card"><h2>${esc(o.code)} · ${esc(o.product_name)}</h2><div class="kv">
          <div>Category</div><div>${esc(o.category)}</div><div>Customer problem</div><div>${esc(o.customer_problem || "—")}</div>
          <div>Target customer</div><div>${esc(o.target_customer || "—")}</div><div>Status</div><div>${statusBadge(o.status)}</div>
          <div>Score / confidence</div><div>${s ? `${s.total} / ${pct(s.confidence)}` : "not scored"}</div>
          <div>Recommended</div><div>${statusBadge(o.recommended_action)}</div>
          <div>Mandatory gates</div><div>${s ? Object.entries(s.gates).map(([k, v]) => `${esc(k)} ${statusBadge(v === "pass" ? "passed" : v === "fail" ? "failed" : "pending")}`).join(" ") : "—"}</div>
          <div>Still missing</div><div>${esc(d.missing.join(", ") || "nothing")}</div></div></div>
        <div class="card"><h2>Score breakdown</h2>${s ? table([{ h: "Component", k: "k" }, { h: "Value", f: (r) => (r.value == null ? badge("missing", "muted") : scoreBar(r.value * 100)) }, { h: "Basis", k: "basis" }],
          Object.entries(s.components).map(([k, v]) => ({ k, ...v }))) : `<div class="empty">Not scored yet.</div>`}</div>
      </div>
      <div class="card" style="margin-top:16px"><h2>Unit economics (verdict: ${f ? statusBadge(f.verdict) : "—"})</h2>${scen}</div>
      <div class="card" style="margin-top:16px"><h2>Evidence</h2>${table([{ h: "Field", k: "field" }, { h: "Kind", f: (r) => statusBadge(r.kind) }, { h: "Claim", k: "claim" },
        { h: "Source", f: (r) => (r.source_url ? `<a href="${esc(r.source_url)}" target="_blank" rel="noopener noreferrer">link</a>` : badge("no source", "bad")) }, { h: "When", f: (r) => when(r.observed_at) }], d.evidence)}</div>
      <div class="grid two" style="margin-top:16px">
        <div class="card"><h2>Supplier alternatives</h2>${table([{ h: "Supplier", k: "supplier" }, { h: "Unit", num: true, f: (r) => fmt$(r.unit_cost) },
          { h: "Shipping", num: true, f: (r) => fmt$(r.shipping_cost) }, { h: "Days", f: (r) => `${r.ship_days_min ?? "?"}–${r.ship_days_max ?? "?"}` },
          { h: "Verified", f: (r) => (r.verified ? badge("verified", "good") : badge("listed price", "warn")) }], d.supplier_quotes)}</div>
        <div class="card"><h2>Competitor prices</h2>${table([{ h: "Site", k: "domain" }, { h: "Price", num: true, f: (r) => fmt$(r.price) }, { h: "Method", k: "method" }, { h: "Seen", f: (r) => when(r.observed_at) }], d.competitors)}</div>
      </div>
      <div class="card" style="margin-top:16px"><h2>Decision history</h2>${table([{ h: "#", k: "id", num: true }, { h: "Decision", f: (r) => statusBadge(r.decision) },
        { h: "Justification", k: "justification" }, { h: "QA", f: (r) => statusBadge(r.verification_status) }, { h: "When", f: (r) => when(r.created_at) }], d.decisions)}</div>`;
  },

  async competitors() {
    const rows = await api("/api/competitors");
    return `<div class="card"><h2>Competitor database</h2><p class="muted">Facts only (price, availability) from public pages that publish structured product data, or recorded by hand with a link. robots.txt is respected.</p>
      ${table([{ h: "Domain", k: "domain" }, { h: "Observations", k: "observations", num: true }, { h: "Min price", num: true, f: (r) => fmt$(r.min_price) },
        { h: "Max price", num: true, f: (r) => fmt$(r.max_price) }, { h: "Last seen", f: (r) => when(r.last_seen) }], rows, "No competitors observed yet.")}</div>`;
  },

  async decisions() {
    const rows = await api("/api/decisions");
    return `<div class="card"><h2>Every recorded decision</h2>${table([{ h: "#", k: "id", num: true }, { h: "Opportunity", f: (r) => `${esc(r.code || "")} ${esc(r.product_name || "")}` },
      { h: "Agent", k: "agent_id" }, { h: "Decision", f: (r) => statusBadge(r.decision) }, { h: "Confidence", num: true, f: (r) => pct(r.confidence) },
      { h: "Reasoning", k: "justification" }, { h: "Alternatives", f: (r) => esc((r.alternatives || []).join(", ")) },
      { h: "QA", f: (r) => statusBadge(r.verification_status) }, { h: "Approval", f: (r) => statusBadge(r.approval_status) },
      { h: "Outcome", f: (r) => esc(r.actual_outcome || "—") }], rows, "No decisions yet.")}</div>`;
  },

  async activity() {
    const rows = await api("/api/activity");
    return `<div class="card"><h2>Live activity (real actions only)</h2>${table([{ h: "When", f: (r) => when(r.ts) }, { h: "Agent", k: "agent_id" },
      { h: "Action", f: (r) => `${esc(r.action)}${r.simulated ? " " + badge("SIMULATED", "sim") : ""}` },
      { h: "Level", f: (r) => statusBadge({ info: "ok", warning: "degraded", error: "error", security: "pending" }[r.level] || r.level) }, { h: "Detail", k: "detail" }], rows,
      "No activity yet. Nothing is shown until an agent actually does something.")}</div>`;
  },

  async health() {
    const [h, integ] = await Promise.all([api("/api/health"), api("/api/integrations")]);
    return `<div class="grid">${tile("Status", statusBadge(h.status))}${tile("Mode", esc(h.mode))}${tile("Emergency stop", h.emergency_stop ? badge("ACTIVE", "bad") : badge("off", "good"))}
        ${tile("Errors (24h)", h.errors_24h)}${tile("Dead-letter tasks", h.queue.dead)}${tile("Workers", h.workers.length)}</div>
      ${h.alerts.map((a) => `<div class="alert" style="margin-top:12px">${esc(a)}</div>`).join("")}
      <div class="card" style="margin-top:16px"><h2>Workers</h2>${table([{ h: "Worker", k: "worker_id" }, { h: "Host", k: "host" }, { h: "Status", f: (r) => statusBadge(r.stale ? "blocked" : r.status) },
        { h: "Last heartbeat", f: (r) => when(r.last_beat) }, { h: "Tasks run", k: "tasks_run", num: true }], h.workers, "No worker has run yet.")}</div>
      <div class="card" style="margin-top:16px"><h2>Integration capability matrix</h2>${table([{ h: "Integration", k: "integration" }, { h: "Capability", k: "capability" },
        { h: "Status", f: (r) => statusBadge(r.status) }, { h: "Notes", k: "notes" }, { h: "Checked", f: (r) => when(r.checked_at) }], integ)}</div>
      <div class="card" style="margin-top:16px"><h2>Schedule</h2>${table([{ h: "Job", k: "job" }, { h: "Agent", k: "agent_id" }, { h: "Every (min)", k: "every_minutes", num: true },
        { h: "Last queued", f: (r) => when(r.last_enqueued_at) }], h.schedule)}</div>
      <div class="card" style="margin-top:16px"><h2>Dead-letter queue</h2>${table([{ h: "#", k: "id", num: true }, { h: "Agent", k: "agent_id" }, { h: "Type", k: "type" },
        { h: "Error", f: (r) => esc((r.error || "").slice(0, 240)) }, { h: "", f: (r) => SNAP ? "" : `<button onclick="retryTask(${r.id})">Retry</button>` }], h.dead_letters, "Empty.")}</div>`;
  },

  async shopify() {
    const s = await api("/api/shopify");
    return `<div class="card"><h2>Stores</h2>${table([{ h: "Store", k: "name" }, { h: "Type", f: (r) => badge(r.type.toUpperCase(), "sim") }, { h: "Status", k: "status" }], s.stores)}
      <p class="muted">A real development store connects once its app credentials are in the Commerce AI HQ environment. Nothing is ever published without owner approval.</p></div>
      <div class="card" style="margin-top:16px"><h2>Capabilities</h2>${table([{ h: "Capability", k: "capability" }, { h: "Status", f: (r) => statusBadge(r.status) }, { h: "Notes", k: "notes" }], s.capabilities)}</div>
      <div class="card" style="margin-top:16px"><h2>Products ${badge("SIMULATED", "sim")}</h2>${table([{ h: "ID", k: "gid" }, { h: "Title", k: "title" }, { h: "Status", f: (r) => statusBadge(r.status.toLowerCase()) },
        { h: "Price", num: true, f: (r) => fmt$(r.price) }, { h: "Updated", f: (r) => when(r.updated_at) }], s.products, "No products.")}</div>
      <div class="card" style="margin-top:16px"><h2>Catalog change history</h2>${table([{ h: "When", f: (r) => when(r.ts) }, { h: "Store", k: "store" }, { h: "Product", k: "product_gid" },
        { h: "Change", k: "change" }, { h: "By", k: "agent_id" }], s.changes)}</div>`;
  },

  async finance() {
    const f = await api("/api/finance");
    return `<div class="grid">${tile("Revenue", fmt$(f.actual.revenue))}${tile("Product costs", fmt$(f.actual.product_costs))}${tile("Advertising", fmt$(f.actual.advertising))}
        ${tile("Refunds", fmt$(f.actual.refunds))}${tile("AI API today", fmt$(f.ai_spend.day_usd))}${tile("AI API this month", fmt$(f.ai_spend.month_usd))}</div>
      <p class="muted">${esc(f.actual.note)}</p>
      <div class="card"><h2>Product financial analyses (estimates)</h2>${table([{ h: "Opportunity", f: (r) => `<a href="#opp/${r.opportunity_id}">${esc(r.code)} ${esc(r.product_name)}</a>` },
        { h: "Verdict", f: (r) => statusBadge(r.verdict) }, { h: "When", f: (r) => when(r.created_at) }], f.analyses, "No analyses yet.")}</div>`;
  },

  async later() {
    return `<div class="card"><h2>Orders &amp; fulfillment, customer support, marketing</h2>
      <p>These sections are <b>not built yet</b> and show no numbers on purpose. They come in Phase 5, after a product passes validation and a store goes live with your approval.</p>
      <ul class="plain"><li>Orders &amp; fulfillment: needs a live store and a supplier integration.</li><li>Customer support: needs a live store and a support inbox.</li><li>Marketing: needs a validated product and an approved budget.</li></ul></div>`;
  },

  async controls() {
    const st = await api("/api/settings");
    const v = (k) => (st[k] ? st[k].value : null);
    const ro = SNAP ? `<p class="alert">Read-only snapshot: controls work on the live Command Center.</p>` : "";
    return `${ro}<div class="grid two">
      <div class="card"><h2>Operating mode</h2><p>Current: <b>${esc(v("mode"))}</b> · commercial launch authorized: <b>${v("commercial_launch_authorized") ? "yes" : "no"}</b></p>
        <div class="row"><select id="mode">${["development", "simulation", "supervised", "autopilot"].map((m) => `<option ${m === v("mode") ? "selected" : ""}>${m}</option>`).join("")}</select>
        <button class="primary" onclick="setMode()">Set mode</button></div></div>
      <div class="card"><h2>Emergency stop</h2><p>Status: ${v("emergency_stop") ? badge("ACTIVE", "bad") : badge("off", "good")}</p>
        <div class="row"><button class="danger" onclick="estop(true)">Stop all external actions</button><button onclick="estop(false)">Clear stop</button></div></div>
      <div class="card"><h2>Financial limits</h2><pre>${esc(JSON.stringify(v("financial_limits"), null, 2))}</pre></div>
      <div class="card"><h2>Scoring weights (hypotheses)</h2><pre>${esc(JSON.stringify(v("scoring_weights"), null, 2))}</pre></div>
      <div class="card"><h2>AI policy</h2><pre>${esc(JSON.stringify({ enabled: v("ai_policy")?.enabled, budgets: v("ai_policy")?.budgets, levels: v("ai_policy")?.levels }, null, 2))}</pre></div>
      <div class="card"><h2>Excluded categories</h2><ul class="plain">${(v("category_restrictions") || []).map((c) => `<li>${esc(c)}</li>`).join("")}</ul></div>
      <div class="card"><h2>Owner token</h2><p class="muted">Needed for controls when the Command Center is not on this computer. Stored only in this browser.</p>
        <div class="row"><input id="tok" type="password" placeholder="owner token"><button onclick="saveTok()">Save</button></div></div>
    </div>`;
  },
};

async function setMode() { await act("/api/control/mode", { mode: $("#mode").value }); }
async function estop(active) { await act("/api/control/emergency-stop", { active, reason: active ? "owner pressed stop" : "owner cleared" }); }
async function retryTask(id) { await act(`/api/tasks/${id}/retry`, {}); }
function saveTok() { store.set("ownerToken", $("#tok").value); alertMsg("Saved."); }
function alertMsg(m) { const p = $("#pills"); p.insertAdjacentHTML("afterbegin", `<span class="pill">${esc(m)}</span>`); setTimeout(() => p.firstChild && p.firstChild.remove(), 4000); }
async function act(path, body) {
  try { await api(path, { method: "POST", body: JSON.stringify(body) }); alertMsg("Done."); route(); } catch (e) { alertMsg(e.message); }
}

function nav(active) {
  $("#nav").innerHTML = SECTIONS.map(([g, items]) => `<li class="group">${g}</li>` + items.map(([id, label]) =>
    `<li><a href="#${id}" class="${id === active ? "active" : ""}">${label}</a></li>`).join("")).join("");
}

async function pills() {
  try {
    const o = await api("/api/overview");
    $("#pills").innerHTML = `${SNAP ? `<span class="pill"><b>Snapshot</b> ${esc(new Date(SNAP._generated_at).toLocaleString())}</span>` : ""}
      <span class="pill">Mode <b>${esc(o.mode)}</b></span><span class="pill">Health ${statusBadge(o.health)}</span>
      ${o.emergency_stop ? `<span class="pill">${badge("EMERGENCY STOP", "bad")}</span>` : ""}`;
  } catch (e) { $("#pills").innerHTML = `<span class="pill">${badge("API unreachable", "bad")}</span>`; }
}

async function route() {
  const [name, arg] = (location.hash.slice(1) || "overview").split("/");
  const all = Object.fromEntries(SECTIONS.flatMap(([, i]) => i));
  nav(name === "opp" ? "opportunities" : name);
  $("#title").textContent = name === "opp" ? "Opportunity" : all[name] || "Overview";
  document.body.classList.remove("nav-open");
  try { $("#view").innerHTML = await (VIEWS[name] || VIEWS.overview)(arg); }
  catch (e) { $("#view").innerHTML = `<div class="alert crit">Could not load: ${esc(e.message)}</div>`; }
  pills();
}

const tip = document.createElement("div"); tip.className = "tip"; document.body.appendChild(tip);
document.addEventListener("mousemove", (e) => {
  const t = e.target.closest && e.target.closest("[data-tip]");
  if (!t) { tip.style.display = "none"; return; }
  tip.textContent = t.getAttribute("data-tip"); tip.style.display = "block";
  tip.style.left = e.clientX + 12 + "px"; tip.style.top = e.clientY + 12 + "px";
});
const savedTheme = store.get("theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
document.documentElement.dataset.theme = savedTheme;
$("#theme").onclick = () => { const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = t; store.set("theme", t); };
window.addEventListener("hashchange", route);
route();
if (!SNAP) setInterval(() => { if (!document.hidden && ["overview", "activity", "health", "agents"].includes((location.hash.slice(1) || "overview").split("/")[0])) route(); }, 30000);
