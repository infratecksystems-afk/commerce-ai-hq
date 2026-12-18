from commerce_hq.offers import contribution, evaluate, floor_price, load_inputs, markdown, passes_floor

KW = dict(payment_pct=0.029, payment_fixed=0.30, handling=1.0, refund_pct=0.08)


def test_contribution_matches_pr17_table():
    # PR 17 table: filter $39.99 at list cost $25.15 -> +$9.18 ; refill $14.99 at sale cost $5.79 -> +$6.27
    assert contribution(39.99, 25.15, **KW) == 9.18
    assert contribution(14.99, 5.79, **KW) == 6.27


def test_floor_rule():
    assert passes_floor(39.99, 9.18)
    assert not passes_floor(14.99, 6.27)          # under $8
    assert not passes_floor(100.0, 10.0)          # under 15%


def test_floor_price_is_lowest_safe_99_price():
    for cost in (5.79, 11.89, 25.15, 49.65):
        p = floor_price(cost, **KW)
        assert passes_floor(p, contribution(p, cost, **KW))
        lower = p - 1.0
        assert not passes_floor(lower, contribution(lower, cost, **KW))


def test_commission_raises_floor():
    assert floor_price(25.15, commission_pct=0.10, **KW) > floor_price(25.15, **KW)


def test_inputs_evaluate_and_render():
    inputs = load_inputs()
    rows = evaluate(inputs, "list")
    starter = next(r for r in rows if r["offer"].startswith("Starter set"))
    assert starter["live_now"]["contribution"] < 0          # live set price loses money at list cost
    assert "Lowest safe price" in markdown(inputs)


def test_experiment_register_valid_and_ranked():
    from commerce_hq.experiments import ranked, validate
    rows = ranked()
    assert len(rows) >= 10
    assert rows == sorted(rows, key=lambda e: -e["ice"])
    assert validate({"id": "X", "impact": 11}) != []


def test_closed_or_running_experiments_state_a_result():
    """Friday re-score rule: an experiment that is running, done or stopped says what real data showed."""
    from commerce_hq.experiments import ranked

    for e in ranked():
        if e["status"] in {"running", "done", "stopped"}:
            assert e.get("result"), f"{e['id']} is {e['status']} without a result"
            assert e.get("rescored"), f"{e['id']} has no re-score date"
