import json

import pytest

from commerce_hq.catalog_readiness import SNAPSHOT, audit, check_product, check_shop, report
from commerce_hq.experiments import readout

GOOD = {
    "title": "Good", "status": "ACTIVE", "descriptionHtml": "<p>" + "word " * 130 + "</p>",
    "seo": {"title": "A fine title", "description": "x" * 100},
    "category": {"fullName": "Shower Water Filters"}, "productType": "Shower Filter", "tags": [],
    "media": {"nodes": [{"alt": "photo of the filter", "mediaContentType": "IMAGE"}]},
    "variants": {"nodes": [{"title": "One", "sku": "KW-1"}]},
}


def test_complete_product_has_no_gaps():
    assert check_product(GOOD) == []


def test_gaps_are_found():
    bad = {**GOOD, "descriptionHtml": "<p>short</p>", "category": None, "seo": {},
           "media": {"nodes": [{"alt": "", "mediaContentType": "IMAGE"}]},
           "variants": {"nodes": [{"title": "One", "sku": ""}]}, "tags": ["verify-before-launch"]}
    issues = " | ".join(g["issue"] for g in check_product(bad))
    for needle in ("words", "alt text", "SEO title", "meta description", "category", "without SKU", "internal tag"):
        assert needle in issues


def test_no_images_is_high():
    gaps = check_product({**GOOD, "media": {"nodes": []}})
    assert gaps and gaps[0]["severity"] == "high"


def test_missing_policy_flagged():
    gaps = check_shop({"shopPolicies": [{"type": "REFUND_POLICY"}]})
    assert len(gaps) == 4 and all(g["severity"] == "high" for g in gaps)


def test_never_suggests_inventing_gtins():
    text = json.dumps(check_product({**GOOD, "variants": {"nodes": [{"title": "One", "sku": ""}]}}))
    assert "GTIN" not in text and "barcode" not in text.lower()


def test_real_snapshot_scores_and_is_not_simulated():
    snap = json.loads(SNAPSHOT.read_text())
    assert "not simulated" in snap["_source"]
    result = audit(snap)
    assert result["products_checked"] == 2
    assert 0 <= result["score"] <= 100
    assert "Catalog readiness" in report(result)


def test_readout_too_early_at_tonights_traffic():
    r = readout(20, 0, 23, 1)
    assert r["verdict"] == "too early"


def test_readout_clear_winner_and_repeatable():
    r = readout(1000, 20, 1000, 45)
    assert r["verdict"] == "B wins" and r["chance_b_better"] >= 0.95
    assert readout(1000, 20, 1000, 45) == r
    assert readout(1000, 45, 1000, 20)["verdict"] == "A wins"


def test_readout_no_clear_winner():
    assert readout(500, 20, 500, 22)["verdict"] == "no clear winner"


def test_readout_rejects_bad_input():
    with pytest.raises(ValueError):
        readout(10, 11, 10, 1)
