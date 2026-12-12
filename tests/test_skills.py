"""Repo skills must be well-formed; our own skills keep the approval guardrails."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".claude" / "skills"
OWN = {"shopify-product-listing", "store-launch-readiness", "ad-creative-pack", "customer-support-reply"}


def _skills():
    return sorted(SKILLS.glob("*/SKILL.md"))


def _vendored():
    rows = (SKILLS / "VENDORED.md").read_text(encoding="utf-8").splitlines()
    return {r.split("|")[1].strip() for r in rows if r.startswith("| ") and not r.startswith("| Skill")}


def test_own_skills_exist():
    assert OWN <= {p.parent.name for p in _skills()}


def test_frontmatter():
    for path in _skills():
        text = path.read_text(encoding="utf-8")
        assert text.startswith("---\n"), path
        head = text.split("---", 2)[1]
        assert f"name: {path.parent.name}" in head, path
        assert "description:" in head, path


def test_own_skills_reference_approvals():
    for name in OWN:
        assert "approval" in (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").lower(), name


def test_every_skill_is_own_or_vendored_with_license():
    vendored = _vendored()
    for path in _skills():
        name = path.parent.name
        assert name in OWN or name in vendored, f"{name} not registered in VENDORED.md"
    assert (SKILLS / "_licenses" / "marketingskills-MIT.txt").exists()


def test_vendored_skills_have_no_executables():
    for f in SKILLS.rglob("*"):
        if f.is_file():
            assert f.suffix in {".md", ".txt"}, f


def test_marketing_context_keeps_guardrails():
    text = (ROOT / ".claude" / "product-marketing.md").read_text(encoding="utf-8")
    assert "approvals" in text and "No fake reviews" in text
