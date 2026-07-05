from datetime import UTC, datetime
from decimal import Decimal

import pytest

from algotrade.events.bus import EventBus
from algotrade.events.market import TickerEvent, TradeEvent


@pytest.fixture
def event_bus():
    return EventBus(default_max_size=10)


async def test_publish_subscribe(event_bus):
    queue = event_bus.subscribe(TradeEvent)

    now = datetime.now(UTC)
    event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="1",
        price=Decimal("100"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    await event_bus.publish(event)

    assert queue.qsize() == 1
    received = await queue.get()
    assert received.event_id == event.event_id


async def test_wildcard_subscription(event_bus):
    queue = event_bus.subscribe("*")

    now = datetime.now(UTC)
    trade = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="1",
        price=Decimal("100"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    ticker = TickerEvent(
        exchange="binance",
        symbol="BTC/USDT",
        bid=Decimal("99"),
        ask=Decimal("100"),
        last=Decimal("99.5"),
        volume_24h=Decimal("1000"),
        exchange_ts=now,
        received_ts=now,
    )

    await event_bus.publish(trade)
    await event_bus.publish(ticker)

    assert queue.qsize() == 2
    r1 = await queue.get()
    r2 = await queue.get()
    assert isinstance(r1, TradeEvent)
    assert isinstance(r2, TickerEvent)


async def test_typed_routing(event_bus):
    trade_queue = event_bus.subscribe(TradeEvent)
    ticker_queue = event_bus.subscribe(TickerEvent)

    now = datetime.now(UTC)
    trade = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="1",
        price=Decimal("100"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    await event_bus.publish(trade)

    assert trade_queue.qsize() == 1
    assert ticker_queue.qsize() == 0


async def test_backpressure_drop_oldest(event_bus):
    # Subscribe with small size and block_on_full=False (drop oldest policy)
    queue = event_bus.subscribe(TradeEvent, max_size=2, block_on_full=False)

    now = datetime.now(UTC)
    events = [
        TradeEvent(
            exchange="binance",
            symbol="BTC/USDT",
            trade_id=str(i),
            price=Decimal("100") + Decimal(str(i)),
            quantity=Decimal("1"),
            side="buy",
            exchange_ts=now,
            received_ts=now,
        )
        for i in range(5)
    ]

    for event in events:
        await event_bus.publish(event)

    assert queue.qsize() == 2
    # Should contain the last two events (3 and 4) since oldest were dropped
    e1 = await queue.get()
    e2 = await queue.get()
    assert e1.trade_id == "3"
    assert e2.trade_id == "4"


async def test_unsubscribe(event_bus):
    queue = event_bus.subscribe(TradeEvent)

    now = datetime.now(UTC)
    trade = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="1",
        price=Decimal("100"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    await event_bus.publish(trade)
    assert queue.qsize() == 1

    # Empty queue
    await queue.get()

    event_bus.unsubscribe(TradeEvent, queue)
    await event_bus.publish(trade)
    assert queue.qsize() == 0
