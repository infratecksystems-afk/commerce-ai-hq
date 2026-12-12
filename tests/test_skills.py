"""Repo skills must be well-formed and keep the approval guardrails."""
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / ".claude" / "skills"


def _skills():
    return sorted(SKILLS.glob("*/SKILL.md"))


def test_skills_exist():
    assert len(_skills()) >= 4


def test_frontmatter_and_guardrails():
    for path in _skills():
        text = path.read_text(encoding="utf-8")
        assert text.startswith("---\n"), path
        head = text.split("---", 2)[1]
        assert f"name: {path.parent.name}" in head, path
        assert "description:" in head, path
        assert "approval" in text.lower(), f"{path} must reference the approval rule"
