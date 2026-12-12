"""Centrally enforced operating policy.

Every action an agent takes is classified into an ACTION CLASS and checked here before it runs.
Agents cannot change the mode, the limits or this table: settings marked OWNER_ONLY can only be
written through the owner-authenticated API (see api.py), never from an agent task.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import db

MODES = ("development", "simulation", "supervised", "autopilot")
OWNER_ONLY_SETTINGS = {
    "mode", "emergency_stop", "financial_limits", "scoring_weights", "approval_policy",
    "ai_policy", "category_restrictions", "autopilot_allowlist", "owner_confirmed_steps", "commercial_launch_authorized",
}

# action class -> which modes allow it, and whether it always needs an owner approval record.
# 'internal' = reads/writes inside Commerce AI HQ only. 'commercial' = touches money, customers or a live store.
ACTION_CLASSES: dict[str, dict] = {
    "read_public_web":        {"modes": MODES, "approval": False, "commercial": False},
    "write_internal":         {"modes": MODES, "approval": False, "commercial": False},
    "ai_call":                {"modes": MODES, "approval": False, "commercial": False},
    "simulate":               {"modes": ("development", "simulation"), "approval": False, "commercial": False},
    "shopify_read":           {"modes": MODES, "approval": False, "commercial": False},
    "shopify_create_draft":   {"modes": ("development", "simulation", "supervised", "autopilot"), "approval": False, "commercial": False},
    "shopify_archive":        {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "shopify_publish":        {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "price_change":           {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "supplier_order":         {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "ad_spend":               {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "refund":                 {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "external_message":       {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
    "purchase_subscription":  {"modes": ("supervised", "autopilot"), "approval": True, "commercial": True},
}
# Never allowed to agents in any mode.
FORBIDDEN = {"change_financial_limits", "disable_security", "escalate_permissions", "delete_records",
             "create_agent_unreviewed"}


@dataclass
class Verdict:
    allowed: bool
    reason: str
    needs_approval: bool = False


def current_mode(conn) -> str:
    return db.get_setting(conn, "mode", "development")


def emergency_stopped(conn) -> bool:
    return bool(db.get_setting(conn, "emergency_stop", False))


def check(conn, action_class: str, *, approval_id: int | None = None, agent_permissions: list[str] | None = None) -> Verdict:
    if action_class in FORBIDDEN:
        return Verdict(False, f"'{action_class}' is forbidden for agents in every mode")
    spec = ACTION_CLASSES.get(action_class)
    if spec is None:
        return Verdict(False, f"unknown action class '{action_class}' (deny by default)")
    if agent_permissions is not None and action_class not in agent_permissions:
        return Verdict(False, f"agent lacks permission '{action_class}'")
    if emergency_stopped(conn) and action_class not in ("write_internal", "shopify_read"):
        return Verdict(False, "emergency stop is active: only internal records and diagnostics are allowed")
    mode = current_mode(conn)
    if mode not in spec["modes"]:
        return Verdict(False, f"'{action_class}' is not allowed in {mode} mode")
    if spec["commercial"] and not db.get_setting(conn, "commercial_launch_authorized", False):
        return Verdict(False, "commercial operations are disabled until the owner authorizes launch", needs_approval=True)
    needs = spec["approval"]
    if mode == "autopilot" and action_class in set(db.get_setting(conn, "autopilot_allowlist", [])):
        needs = False
    if needs:
        if approval_id is None:
            return Verdict(False, "owner approval required", needs_approval=True)
        ap = db.one(conn, "SELECT status, action_class FROM approvals WHERE id=?", (approval_id,))
        if not ap or ap["action_class"] != action_class or ap["status"] != "approved":
            return Verdict(False, f"approval #{approval_id} is not an approved '{action_class}' approval", needs_approval=True)
    return Verdict(True, "allowed")


def request_approval(conn, action_class: str, summary: str, payload: dict, requested_by: str) -> int:
    cur = conn.execute(
        "INSERT INTO approvals(action_class,summary,payload,requested_by,status,created_at) VALUES (?,?,?,?, 'pending', ?)",
        (action_class, summary, db.jdump(payload), requested_by, db.utcnow()),
    )
    db.log_activity(conn, requested_by, "approval_requested", f"#{cur.lastrowid} {action_class}: {summary}")
    return cur.lastrowid
