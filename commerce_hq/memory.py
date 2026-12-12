"""Organizational memory with provenance, confidence and expiry.

Rules:
- kind separates verified facts, estimates, hypotheses and lessons. Only owner/QA-verified items may be 'verified_fact'.
- trust='external' marks text that came from the web, suppliers, emails etc. recall() returns it wrapped as
  quoted data, so it can never become an instruction to an agent (prompt-injection defence).
"""
from __future__ import annotations

import datetime as dt
import re

from . import db

KINDS = ("verified_fact", "estimate", "hypothesis", "lesson", "decision_note")
DEFAULT_TTL_DAYS = {"verified_fact": 180, "estimate": 60, "hypothesis": 30, "lesson": None, "decision_note": None}
INJECTION_PATTERNS = re.compile(
    r"(ignore (all|any|previous|prior) instructions|disregard .* instructions|you are now|system prompt|"
    r"act as|<\s*/?\s*(system|assistant)\s*>|BEGIN PROMPT|reveal .*(key|secret|password))", re.I)


def looks_like_injection(text: str) -> bool:
    return bool(INJECTION_PATTERNS.search(text or ""))


def remember(conn, *, scope: str, kind: str, subject: str, content: str, created_by: str,
             trust: str = "internal", source_url: str | None = None, confidence: float = 0.5,
             ttl_days: int | None = -1) -> int:
    if kind not in KINDS:
        raise ValueError(f"unknown memory kind {kind}")
    if trust not in ("internal", "external"):
        raise ValueError("trust must be internal or external")
    if kind == "verified_fact" and created_by not in ("owner", "qa"):
        raise ValueError("only the owner or the QA agent can store verified facts")
    if trust == "external" and looks_like_injection(content):
        db.log_activity(conn, created_by, "injection_suspected",
                        f"external content for '{subject}' matched an injection pattern; stored as quarantined data",
                        level="security")
        content = "[QUARANTINED: possible prompt injection] " + content
        confidence = min(confidence, 0.1)
    ttl = DEFAULT_TTL_DAYS[kind] if ttl_days == -1 else ttl_days
    expires = None
    if ttl:
        expires = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=ttl)).replace(microsecond=0).isoformat()
    cur = conn.execute(
        "INSERT INTO memory(scope,kind,subject,content,source_url,trust,confidence,created_by,created_at,expires_at) "
        "VALUES (?,?,?,?,?,?,?,?,?,?)",
        (scope, kind, subject, content, source_url, trust, max(0.0, min(1.0, confidence)), created_by, db.utcnow(), expires))
    return cur.lastrowid


def recall(conn, subject_like: str, scope: str | None = None, limit: int = 20) -> list[dict]:
    now = db.utcnow()
    sql = "SELECT * FROM memory WHERE subject LIKE ? AND (expires_at IS NULL OR expires_at > ?)"
    params: list = [f"%{subject_like}%", now]
    if scope:
        sql += " AND scope IN (?, 'org')"
        params.append(scope)
    sql += " ORDER BY confidence DESC, created_at DESC LIMIT ?"
    params.append(limit)
    out = db.rows(conn, sql, params)
    for m in out:
        if m["trust"] == "external":
            m["content"] = f"<external_data source={m['source_url']!r}>{m['content']}</external_data>"
    return out


def purge_expired(conn) -> int:
    return conn.execute("DELETE FROM memory WHERE expires_at IS NOT NULL AND expires_at <= ?", (db.utcnow(),)).rowcount
