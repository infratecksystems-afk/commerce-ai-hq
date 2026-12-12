"""Agent registry. Only agents with executable handlers are registered as operational.
The other 14 agents in the organization chart are documented in docs/AGENTS.md as 'planned' and are not
shown as working agents anywhere.
"""
from . import competitor, decision, finance, market_intel, master, product_discovery, shopify

OPERATIONAL = [master.SPEC, decision.SPEC, market_intel.SPEC, product_discovery.SPEC, competitor.SPEC,
               finance.SPEC, shopify.SPEC, decision.QA_SPEC]
REGISTRY = {s.id: s for s in OPERATIONAL}

PLANNED = [
    (4, "Emerging Trends", "Logic implemented inside Market Intelligence (trends.py); separate agent when more sources exist"),
    (7, "Consumer Behavior", "Phase 2"), (8, "Supplier Intelligence", "Phase 3 (quotes recorded manually for now)"),
    (11, "Branding & Website Design", "Phase 4, after a niche is validated"),
    (12, "Autonomous Product Management", "Phase 5"), (13, "Pricing & Profit Optimization", "Phase 5"),
    (14, "Order Fulfillment", "Phase 5"), (15, "Customer Support", "Phase 5"), (16, "Marketing & Growth", "Phase 5"),
    (17, "Social Media", "Phase 5"), (18, "Experimentation & Learning", "Phase 5"),
    (19, "Cybersecurity & Compliance", "Controls exist in policy.py/memory.py; agent in Phase 7"),
    (20, "Cloud Infrastructure & DevOps", "Phase 7"), (21, "AI Research & Development", "Phase 6+"),
]
