"""Agent contract. Every operational agent declares identity, responsibilities, task types (its executable
workflows with input requirements), permissions (action classes), KPIs and limits. An agent without at least
one handler is not registered as operational.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .. import db, policy, taskqueue


class TaskInputError(Exception):
    """Bad input: retrying will not help, so the task goes straight to the dead-letter state."""


@dataclass
class AgentSpec:
    id: str
    number: int
    name: str
    reports_to: str | None
    mission: str
    responsibilities: list[str]
    permissions: list[str]                         # policy action classes
    kpis: list[str]
    limits: list[str]
    model_level: int = 1                           # 1 = deterministic, no AI cost
    handlers: dict[str, Callable] = field(default_factory=dict)
    inputs: dict[str, list[str]] = field(default_factory=dict)   # task type -> required payload keys


class Context:
    """What a handler gets: the DB, its task, and guarded helpers. Handlers never touch policy settings."""

    def __init__(self, conn, spec: AgentSpec, task: dict):
        self.conn, self.spec, self.task = conn, spec, task
        self.payload = task.get("payload") or {}

    def require(self, *keys):
        missing = [k for k in keys if self.payload.get(k) in (None, "")]
        if missing:
            raise TaskInputError(f"missing required input(s): {', '.join(missing)}")

    def guard(self, action_class: str, approval_id: int | None = None):
        v = policy.check(self.conn, action_class, approval_id=approval_id, agent_permissions=self.spec.permissions)
        if not v.allowed:
            db.log_activity(self.conn, self.spec.id, "action_blocked", f"{action_class}: {v.reason}",
                            self.task.get("id"), level="warning")
            raise PermissionError(v.reason)
        return v

    def log(self, action: str, detail: str = "", level: str = "info", simulated: bool = False):
        db.log_activity(self.conn, self.spec.id, action, detail, self.task.get("id"), level, simulated)

    def delegate(self, agent_id: str, type: str, payload: dict, key: str | None = None, priority: int = 5,
                 depends_on: list[int] | None = None) -> int:
        tid, created = taskqueue.enqueue(
            self.conn, agent_id=agent_id, type=type, payload=payload, created_by=self.spec.id,
            idempotency_key=key, parent_id=self.task.get("id"), priority=priority, depends_on=depends_on)
        if created:
            self.message(agent_id, "research" if type.startswith(("scan", "discover")) else "report",
                         {"delegated_task": tid, "type": type})
        return tid

    def message(self, to_agent: str, kind: str, body: dict):
        self.conn.execute("INSERT INTO messages(from_agent,to_agent,kind,task_id,body,created_at) VALUES (?,?,?,?,?,?)",
                          (self.spec.id, to_agent, kind, self.task.get("id"), db.jdump(body), db.utcnow()))
