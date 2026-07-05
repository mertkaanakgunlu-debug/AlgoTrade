from datetime import UTC, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from algotrade.common.types import (
    ConnectionState,
    OrderSide,
    OrderStatus,
    OrderType,
    RiskAction,
    SystemMode,
)
from algotrade.events.market import OrderBookLevel, OrderBookSnapshot, TradeEvent
from algotrade.events.order import Order
from algotrade.events.risk import RiskDecision
from algotrade.events.signal import OrderIntent
from algotrade.events.system import ConnectionStatusEvent, SystemStateEvent


def test_trade_event_creation_and_immutability():
    now = datetime.now(UTC)
    event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="12345",
        price=Decimal("10000.50"),
        quantity=Decimal("1.5"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    assert event.price == Decimal("10000.50")
    assert isinstance(event.price, Decimal)
    assert event.quantity == Decimal("1.5")
    assert isinstance(event.quantity, Decimal)

    with pytest.raises(
        ValidationError if hasattr(ValidationError, "__class__") else TypeError,
    ):
        event.price = Decimal("10001.00")  # type: ignore


def test_trade_event_serialization_roundtrip():
    now = datetime(2026, 7, 6, 2, 0, 0, tzinfo=UTC)
    event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="12345",
        price=Decimal("10000.50"),
        quantity=Decimal("1.5"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    json_data = event.model_dump_json()
    parsed_event = TradeEvent.model_validate_json(json_data)

    assert parsed_event.event_id == event.event_id
    assert parsed_event.price == event.price
    assert isinstance(parsed_event.price, Decimal)
    assert parsed_event.quantity == event.quantity
    assert isinstance(parsed_event.quantity, Decimal)
    assert parsed_event.exchange_ts == event.exchange_ts


def test_order_book_snapshot_nested_validation():
    now = datetime.now(UTC)
    bids = [OrderBookLevel(price=Decimal("100.0"), quantity=Decimal("1.0"))]
    asks = [OrderBookLevel(price=Decimal("101.0"), quantity=Decimal("2.0"))]

    snapshot = OrderBookSnapshot(
        exchange="binance",
        symbol="BTC/USDT",
        bids=bids,
        asks=asks,
        exchange_ts=now,
        received_ts=now,
        sequence=1,
        last_update_id=10,
    )

    assert len(snapshot.bids) == 1
    assert snapshot.bids[0].price == Decimal("100.0")
    assert isinstance(snapshot.bids[0].price, Decimal)


def test_order_intent_and_signal_events():
    intent = OrderIntent(
        strategy_id="ma_crossover",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type=OrderType.LIMIT,
        quantity=Decimal("0.5"),
        limit_price=Decimal("9500.0"),
        reason="cross_up",
    )
    assert intent.side == OrderSide.BUY
    assert intent.order_type == OrderType.LIMIT
    assert intent.quantity == Decimal("0.5")
    assert intent.limit_price == Decimal("9500.0")


def test_risk_decision():
    decision = RiskDecision(
        order_intent_id="intent_123",
        action=RiskAction.APPROVE,
        reason="all_clear",
        risk_check_duration_us=150,
    )
    assert decision.action == RiskAction.APPROVE
    assert decision.risk_check_duration_us == 150


def test_order_model_mutation():
    now = datetime.now(UTC)
    order = Order(
        client_order_id="client_123",
        strategy_id="ma_crossover",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        order_type=OrderType.LIMIT,
        quantity=Decimal("1.0"),
        limit_price=Decimal("10000.0"),
        status=OrderStatus.CREATED,
        order_intent_id="intent_123",
        risk_decision_id="risk_123",
        created_ts=now,
    )

    assert order.status == OrderStatus.CREATED
    assert order.remaining_quantity == Decimal("1.0")

    # Mutating Order status (Order is a mutable entity)
    order.status = OrderStatus.SUBMITTED
    order.filled_quantity = Decimal("0.4")
    assert order.status == OrderStatus.SUBMITTED
    assert order.remaining_quantity == Decimal("0.6")


def test_system_events():
    conn_event = ConnectionStatusEvent(
        exchange="binance",
        stream="trade",
        state=ConnectionState.CONNECTED,
        clock_drift_ms=12.5,
    )
    assert conn_event.state == ConnectionState.CONNECTED
    assert conn_event.clock_drift_ms == 12.5

    sys_event = SystemStateEvent(
        mode=SystemMode.PAPER,
        reason="startup",
        triggered_by="user",
    )
    assert sys_event.mode == SystemMode.PAPER
