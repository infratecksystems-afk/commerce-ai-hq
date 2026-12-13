"""Telegram command center (owner only).

Long-polls the official Bot API (getUpdates) and answers commands from ONE allow-listed chat
(TELEGRAM_OWNER_CHAT_ID). Messages from any other chat are ignored and logged as security events.
The bot token comes from TELEGRAM_BOT_TOKEN in the environment, never from chat.

Commands
  /status              health, mode, store snapshot age, open findings
  /alerts              open P0-P2 alerts from the operations review
  /launch              launch-readiness checklist
  /approvals           pending approvals
  /approve N [note]    approve approval N (owner action, logged)
  /reject N [note]     reject approval N
  /stop                emergency stop (blocks every external action)
  /resume              clear the emergency stop
  /report              short executive report
Each update is handled once (telegram_updates table), so a restart never repeats an approval.
"""
from __future__ import annotations

import os

import httpx

from . import db, launch, store_state
from .agents.master import build_report, health_snapshot

API = "https://api.telegram.org"


class Bot:
    def __init__(self, conn, token: str, owner_chat_id: str, transport=None):
        self.conn, self.token, self.owner = conn, token, str(owner_chat_id)
        self._transport = transport

    @classmethod
    def from_env(cls, conn):
        t, c = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_OWNER_CHAT_ID")
        return cls(conn, t, c) if t and c else None

    def _call(self, method: str, payload: dict) -> dict:
        with httpx.Client(timeout=40, transport=self._transport) as c:
            r = c.post(f"{API}/bot{self.token}/{method}", json=payload)
        body = r.json()
        if not body.get("ok"):
            raise RuntimeError(f"Telegram {method} failed: {str(body.get('description'))[:200]}")
        return body["result"]

    def poll_once(self, timeout_s: int = 0) -> int:
        last = self.conn.execute("SELECT MAX(update_id) FROM telegram_updates").fetchone()[0]
        updates = self._call("getUpdates", {"offset": (last or 0) + 1, "timeout": timeout_s, "allowed_updates": ["message"]})
        n = 0
        for u in updates:
            if db.one(self.conn, "SELECT 1 FROM telegram_updates WHERE update_id=?", (u["update_id"],)):
                continue
            msg = u.get("message") or {}
            chat = str((msg.get("chat") or {}).get("id", ""))
            text = (msg.get("text") or "").strip()
            if chat != self.owner:
                reply = None
                db.log_activity(self.conn, "telegram", "telegram_ignored_chat", f"chat {chat}", level="security")
            else:
                reply = handle(self.conn, text)
                self._call("sendMessage", {"chat_id": self.owner, "text": reply[:4000]})
            self.conn.execute("INSERT INTO telegram_updates(update_id,chat_id,text,handled_at,reply) VALUES (?,?,?,?,?)",
                              (u["update_id"], chat, text[:500], db.utcnow(), reply))
            n += 1
        return n

    def notify(self, text: str) -> None:
        """Owner alert (e.g. new approval request). Internal message to the owner only."""
        self._call("sendMessage", {"chat_id": self.owner, "text": text[:4000]})


def self_test(env=None, transport=None) -> dict:
    """Check the owner's Telegram set-up without printing secrets: variables present, token valid (getMe),
    and one test message delivered to the owner chat. Returns a status dict; never raises."""
    env = os.environ if env is None else env
    missing = [k for k in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_OWNER_CHAT_ID") if not env.get(k)]
    if missing:
        return {"status": "blocked", "step": "env", "detail": f"missing environment variable(s): {', '.join(missing)}"}
    bot = Bot(None, env["TELEGRAM_BOT_TOKEN"], env["TELEGRAM_OWNER_CHAT_ID"], transport=transport)
    try:
        me = bot._call("getMe", {})
    except Exception as e:  # noqa: BLE001
        msg = str(e)
        step = "network" if ("agent proxy" in msg or "403" in msg or "allowlist" in msg) else "token"
        return {"status": "blocked" if step == "network" else "failed", "step": step, "detail": msg[:200].replace(env["TELEGRAM_BOT_TOKEN"], "***")}
    try:
        bot.notify("Commerce AI HQ test message: alerts will arrive here. No action needed.")
    except Exception as e:  # noqa: BLE001
        return {"status": "failed", "step": "send", "bot": me.get("username"),
                "detail": str(e)[:200].replace(env["TELEGRAM_BOT_TOKEN"], "***") + " (has the owner pressed Start in the bot chat?)"}
    return {"status": "verified", "step": "send", "bot": me.get("username")}


def handle(conn, text: str) -> str:
    parts = text.split(maxsplit=2)
    cmd = parts[0].lower().split("@")[0] if parts else ""
    if cmd in ("/start", "/help"):
        return "Commands: /status /alerts /launch /approvals /approve N /reject N /stop /resume /report"
    if cmd == "/alerts":
        from .ops import open_alerts
        rows = open_alerts(conn, ("P0", "P1", "P2"))
        return "\n".join(f"{a['level']} {a['message']}" for a in rows) or "No open alerts."
    if cmd == "/status":
        h = health_snapshot(conn)
        snap = store_state.latest(conn)
        m = store_state.money(conn)
        open_f = conn.execute("SELECT COUNT(*) FROM ops_findings WHERE status='open' AND severity IN ('high','critical')").fetchone()[0]
        return (f"Health: {h['status']} | mode: {h['mode']} | stop: {'ON' if h['emergency_stop'] else 'off'}\n"
                f"Store: {('snapshot ' + str(snap['age_hours']) + ' h old') if snap else 'not read yet'} | orders: {m['orders_total']} | revenue: ${m['revenue']:.2f}\n"
                f"Open high-severity findings: {open_f}\nAlerts: {'; '.join(h['alerts']) or 'none'}")
    if cmd == "/launch":
        c = launch.checklist(conn)
        mark = {"done": "✅", "todo": "⬜", "unknown": "❔"}
        return "Launch readiness:\n" + "\n".join(f"{mark[i['status']]} {i['label']} ({i['who']})" for i in c["items"])
    if cmd == "/approvals":
        rows = db.rows(conn, "SELECT id, action_class, summary FROM approvals WHERE status='pending' ORDER BY id")
        return "\n".join(f"#{r['id']} {r['action_class']}: {r['summary']}" for r in rows) or "No pending approvals."
    if cmd in ("/approve", "/reject"):
        if len(parts) < 2 or not parts[1].lstrip("#").isdigit():
            return f"Usage: {cmd} N [note]"
        aid = int(parts[1].lstrip("#"))
        ap = db.one(conn, "SELECT status, summary FROM approvals WHERE id=?", (aid,))
        if not ap or ap["status"] != "pending":
            return f"Approval #{aid} is not pending."
        st = "approved" if cmd == "/approve" else "rejected"
        note = parts[2] if len(parts) > 2 else ""
        conn.execute("UPDATE approvals SET status=?, decided_at=?, decided_by='owner-telegram', note=? WHERE id=?", (st, db.utcnow(), note, aid))
        db.log_activity(conn, "owner", f"approval_{st}", f"#{aid} via Telegram {note}", level="security")
        return f"#{aid} {st}: {ap['summary']}"
    if cmd in ("/stop", "/resume"):
        on = cmd == "/stop"
        db.set_setting(conn, "emergency_stop", on, "owner-telegram")
        db.log_activity(conn, "owner", "emergency_stop_on" if on else "emergency_stop_off", "via Telegram", level="security")
        return "Emergency stop is ON: no external actions will run." if on else "Emergency stop cleared."
    if cmd == "/report":
        r = build_report(conn)
        return (f"Report {r['generated_at'][:16]}Z\nNew opportunities: {len(r['new_opportunities'])}\nDecisions: {len(r['decisions'])}\n"
                f"Failed tasks: {len(r['failed_tasks'])}\nPending approvals: {len(r['pending_approvals'])}\n"
                f"AI spend this month: ${r['ai_spend']['month_usd']:.2f}")
    return "Unknown command. Send /help."
