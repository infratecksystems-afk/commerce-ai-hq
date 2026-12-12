"""Guardrails for store copy kept in the repo (policies, guide articles, marketing docs).

The live store copy is written from these files; they must match the confirmed product (inline filter,
not a shower head), honest delivery times, and the claims policy in .claude/product-marketing.md.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
STORE_FILES = sorted((ROOT / "store" / "policies").glob("*.html")) + sorted(
    (ROOT / "store" / "content" / "articles").glob("*.html")
)
BANNED = [
    r"\b\d{2}(\.\d)?\s?%",            # removal percentages
    r"7 to 15 business days",          # old, wrong delivery window
    r"every 2 to 3 months",            # old, wrong cartridge life
    r"\bcures?\b", r"\btoxic\b", r"\bpoison", r"healthier skin", r"stronger hair",
    r"best[- ]selling", r"only \d+ left", r"as seen on",
    r"Kindwater shower heads?\b", r"your shower head, you can return",
]


def test_store_files_exist():
    assert len(STORE_FILES) >= 9


def test_no_banned_claims_or_stale_facts():
    for path in STORE_FILES:
        text = path.read_text(encoding="utf-8")
        for pattern in BANNED:
            assert not re.search(pattern, text, re.IGNORECASE), f"{path.name}: matches {pattern!r}"


def test_vitamin_c_claims_cite_usda_and_avoid_chloramine_claim():
    for path in STORE_FILES:
        text = path.read_text(encoding="utf-8")
        if "vitamin c" in text.lower() and "reacts with chlorine" in text.lower():
            assert "fs.usda.gov" in text, f"{path.name}: vitamin C claim without its USDA source"
        assert not re.search(r"vitamin c[^.]*neutrali[sz]es[^.]*chloramine", text, re.IGNORECASE) or \
            "we don't make chloramine claims" in text, f"{path.name}: unsupported chloramine claim"


def test_shipping_policy_states_real_window():
    text = (ROOT / "store" / "policies" / "shipping.html").read_text(encoding="utf-8")
    assert "10 to 20 days after you order" in text
