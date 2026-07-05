from algotrade.common.ids import generate_client_order_id, generate_correlation_id


def test_generate_client_order_id():
    strategy_id = "test_strat"
    cid1 = generate_client_order_id(strategy_id)
    cid2 = generate_client_order_id(strategy_id)

    assert cid1 != cid2
    assert cid1.startswith("test-strat_")

    parts = cid1.split("_")
    assert len(parts) == 3
    # Timestamp part should be numeric
    assert parts[1].isdigit()


def test_generate_correlation_id():
    corr1 = generate_correlation_id()
    corr2 = generate_correlation_id()

    assert corr1 != corr2
    assert corr1.startswith("corr_")
