"""Agent registry. Only agents with executable handlers are registered as operational.
The remaining agents in the organization chart are documented in docs/AGENTS.md as 'planned' and are not
shown as working agents anywhere.
"""
from . import competitor, decision, finance, market_intel, master, operations, product_discovery, shopify

OPERATIONAL = [master.SPEC, decision.SPEC, market_intel.SPEC, product_discovery.SPEC, competitor.SPEC,
               finance.SPEC, shopify.SPEC, decision.QA_SPEC, *operations.SPECS]
REGISTRY = {s.id: s for s in OPERATIONAL}

PLANNED = [
    (4, "Emerging Trends", "Logic implemented inside Market Intelligence (trends.py); separate agent when more sources exist"),
    (7, "Consumer Behavior", "Phase 2"), (8, "Supplier Intelligence", "Phase 3 (quotes recorded manually for now)"),
    (11, "Branding & Website Design", "Kindwater store was designed by hand in a build thread (docs/STORE_BUILD.md); no agent workflow yet"),
    (16, "Marketing & Growth", "Phase 5: after launch; video scripts are written by a separate project thread for now"),
    (17, "Social Media", "Phase 5"), (18, "Experimentation & Learning", "Phase 5"),
    (19, "Cybersecurity & Compliance", "Controls exist in policy.py/memory.py; agent in Phase 7"),
    (20, "Cloud Infrastructure & DevOps", "Phase 7"), (21, "AI Research & Development", "Phase 6+"),
]
