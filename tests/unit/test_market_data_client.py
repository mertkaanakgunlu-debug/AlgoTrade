import asyncio
import json
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from websockets.exceptions import ConnectionClosed

from algotrade.common.clock import TestClock
from algotrade.common.types import ConnectionState, SystemMode
from algotrade.config.settings import AppSettings
from algotrade.events.bus import EventBus
from algotrade.events.market import (
    CandleEvent,
    OrderBookDelta,
    OrderBookSnapshot,
    TickerEvent,
    TradeEvent,
)
from algotrade.events.system import ConnectionStatusEvent, SystemStateEvent
from algotrade.market_data.client import BinanceMarketDataClient


def test_symbol_normalization():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT", "ETH/USDT"]
    event_bus = EventBus()
    clock = TestClock()

    client = BinanceMarketDataClient(settings, event_bus, clock)

    # Test internal symbol map
    assert client._symbol_map["BTCUSDT"] == "BTC/USDT"
    assert client._symbol_map["ETHUSDT"] == "ETH/USDT"

    # Test normalization function with unmapped symbols
    trade_payload = {
        "e": "trade",
        "E": 1783305600000,
        "s": "LTCUSDT",
        "t": 123,
        "p": "100.5",
        "q": "1.0",
        "T": 1783305600000,
    }
    event = client.normalize_message(trade_payload)
    assert isinstance(event, TradeEvent)
    assert event.symbol == "LTC/USDT"  # dynamically inferred

    trade_payload["s"] = "BTCUSDC"
    event = client.normalize_message(trade_payload)
    assert isinstance(event, TradeEvent)
    assert event.symbol == "BTCUSDC"  # raw fallback


def test_normalize_message_trade():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    event_bus = EventBus()
    clock = TestClock(datetime(2026, 7, 6, 2, 0, 0, tzinfo=UTC))

    client = BinanceMarketDataClient(settings, event_bus, clock)

    # Buy trade payload
    trade_payload = {
        "stream": "btcusdt@trade",
        "data": {
            "e": "trade",
            "E": 1783305600000,  # 2026-07-06 00:00:00 UTC
            "s": "BTCUSDT",
            "t": 12345,
            "p": "50000.50",
            "q": "0.123",
            "b": 987,
            "a": 654,
            "T": 1783305600000,
            "m": False,  # Maker is seller -> Buy trade
        },
    }

    event = client.normalize_message(trade_payload)
    assert isinstance(event, TradeEvent)
    assert event.exchange == "binance"
    assert event.symbol == "BTC/USDT"
    assert event.trade_id == "12345"
    assert event.price == Decimal("50000.50")
    assert event.quantity == Decimal("0.123")
    assert event.side == "buy"
    assert event.exchange_ts == datetime(2026, 7, 6, 2, 40, tzinfo=UTC)
    assert event.received_ts == clock.utcnow()

    # Sell trade payload
    trade_payload["data"]["m"] = True  # Maker is buyer -> Sell trade
    event = client.normalize_message(trade_payload)
    assert isinstance(event, TradeEvent)
    assert event.side == "sell"


def test_normalize_message_ticker():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    event_bus = EventBus()
    clock = TestClock(datetime(2026, 7, 6, 2, 0, 0, tzinfo=UTC))
    client = BinanceMarketDataClient(settings, event_bus, clock)

    ticker_payload = {
        "stream": "btcusdt@ticker",
        "data": {
            "e": "24hrTicker",
            "E": 1783305600000,
            "s": "BTCUSDT",
            "b": "49999.00",
            "a": "50001.00",
            "c": "50000.50",
            "v": "100.5",
        },
    }

    event = client.normalize_message(ticker_payload)
    assert isinstance(event, TickerEvent)
    assert event.exchange == "binance"
    assert event.symbol == "BTC/USDT"
    assert event.bid == Decimal("49999.00")
    assert event.ask == Decimal("50001.00")
    assert event.last == Decimal("50000.50")
    assert event.volume_24h == Decimal("100.5")


def test_normalize_message_kline():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    event_bus = EventBus()
    clock = TestClock()
    client = BinanceMarketDataClient(settings, event_bus, clock)

    kline_payload = {
        "stream": "btcusdt@kline_1m",
        "data": {
            "e": "kline",
            "E": 1783305605000,
            "s": "BTCUSDT",
            "k": {
                "t": 1783305600000,
                "T": 1783305659999,
                "s": "BTCUSDT",
                "i": "1m",
                "o": "50000.00",
                "c": "50010.00",
                "h": "50015.00",
                "l": "49995.00",
                "v": "10.5",
                "x": True,
            },
        },
    }

    event = client.normalize_message(kline_payload)
    assert isinstance(event, CandleEvent)
    assert event.exchange == "binance"
    assert event.symbol == "BTC/USDT"
    assert event.interval == "1m"
    assert event.open == Decimal("50000.00")
    assert event.close == Decimal("50010.00")
    assert event.high == Decimal("50015.00")
    assert event.low == Decimal("49995.00")
    assert event.volume == Decimal("10.5")
    assert event.is_closed is True
    assert event.open_ts == datetime(2026, 7, 6, 2, 40, tzinfo=UTC)
    assert event.close_ts == datetime(2026, 7, 6, 2, 40, 59, 999000, tzinfo=UTC)


def test_normalize_message_depth():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    event_bus = EventBus()
    clock = TestClock()
    client = BinanceMarketDataClient(settings, event_bus, clock)

    # 1. Delta depth update
    delta_payload = {
        "stream": "btcusdt@depth",
        "data": {
            "e": "depthUpdate",
            "E": 1783305600000,
            "s": "BTCUSDT",
            "U": 100,
            "u": 105,
            "b": [["49999.00", "1.5"]],
            "a": [["50001.00", "2.5"]],
        },
    }

    event = client.normalize_message(delta_payload)
    assert isinstance(event, OrderBookDelta)
    assert event.first_update_id == 100
    assert event.last_update_id == 105
    assert len(event.bids) == 1
    assert event.bids[0].price == Decimal("49999.00")
    assert event.bids[0].quantity == Decimal("1.5")
    assert event.asks[0].price == Decimal("50001.00")
    assert event.asks[0].quantity == Decimal("2.5")

    # 2. Partial depth snapshot
    snapshot_payload = {
        "stream": "btcusdt@depth20",
        "data": {
            "lastUpdateId": 200,
            "bids": [["49998.00", "3.0"]],
            "asks": [["50002.00", "4.0"]],
        },
    }

    event = client.normalize_message(snapshot_payload)
    assert isinstance(event, OrderBookSnapshot)
    assert event.last_update_id == 200
    assert event.sequence == 200
    assert event.bids[0].price == Decimal("49998.00")
    assert event.bids[0].quantity == Decimal("3.0")


@pytest.mark.asyncio
async def test_client_connection_loop():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    event_bus = EventBus()
    clock = TestClock()

    client = BinanceMarketDataClient(settings, event_bus, clock)

    # We want to mock websockets.connect
    mock_ws = AsyncMock()
    # Mock recv to return a message once, then raise ConnectionClosed
    mock_ws.recv.side_effect = [
        json.dumps({
            "stream": "btcusdt@trade",
            "data": {
                "e": "trade",
                "E": 1783305600000,
                "s": "BTCUSDT",
                "t": 123,
                "p": "50000.00",
                "q": "1.0",
                "T": 1783305600000,
            },
        }),
        ConnectionClosed(None, None),  # trigger disconnect
    ]

    class MockConnect:
        async def __aenter__(self):
            return mock_ws

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

    # Subscribe to events to verify we receive them
    conn_queue = event_bus.subscribe(ConnectionStatusEvent)
    trade_queue = event_bus.subscribe(TradeEvent)

    with patch("websockets.connect", return_value=MockConnect()):
        # Run the start method
        await client.start()

        # Give some time for tasks to run
        await asyncio.sleep(0.1)

        # Stop client to prevent infinite loop
        await client.stop()

    # Verify ConnectionStatusEvent publications
    # 1. Connecting
    conn_event = conn_queue.get_nowait()
    assert isinstance(conn_event, ConnectionStatusEvent)
    assert conn_event.state == ConnectionState.CONNECTING
    # 2. Connected
    conn_event = conn_queue.get_nowait()
    assert isinstance(conn_event, ConnectionStatusEvent)
    assert conn_event.state == ConnectionState.CONNECTED
    # 3. Reconnecting (after ConnectionClosed is raised)
    conn_event = conn_queue.get_nowait()
    assert isinstance(conn_event, ConnectionStatusEvent)
    assert conn_event.state == ConnectionState.RECONNECTING

    # Verify TradeEvent publication
    trade_event = trade_queue.get_nowait()
    assert isinstance(trade_event, TradeEvent)
    assert trade_event.price == Decimal("50000.00")


@pytest.mark.asyncio
async def test_client_heartbeat_monitor():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    settings.risk.max_data_staleness_ms = 100  # very short for fast test
    event_bus = EventBus()
    clock = TestClock()

    client = BinanceMarketDataClient(settings, event_bus, clock)
    client._ws = AsyncMock()  # mock the active ws connection
    client.connection_state = ConnectionState.CONNECTED
    client._is_running = True

    original_sleep = asyncio.sleep
    async def mock_sleep(seconds):
        await original_sleep(0.001)

    with patch("asyncio.sleep", side_effect=mock_sleep):
        # Run the monitor task inside the patch context
        monitor_task = asyncio.create_task(client._run_monitor())

        # Wait for the monitor to run, last message was just now, so not stale
        await original_sleep(0.05)
        assert not client._ws.close.called

        # Advance clock to exceed staleness threshold
        clock.advance_by(0.2)  # 200ms elapsed

        # Wait for monitor check
        await original_sleep(0.05)

    # Now verify client._ws.close was called due to staleness!
    assert client._ws.close.called

    # Clean up
    await client.stop()
    monitor_task.cancel()


@pytest.mark.asyncio
async def test_clock_drift_halt():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    settings.risk.max_data_staleness_ms = 5000
    event_bus = EventBus()

    # Let's say local clock is at 2026-07-06 00:00:10 UTC
    clock = TestClock(datetime(2026, 7, 6, 0, 0, 10, tzinfo=UTC))

    client = BinanceMarketDataClient(settings, event_bus, clock)

    # Subscribe to SystemStateEvent
    sys_queue = event_bus.subscribe(SystemStateEvent)

    # Trade payload with exchange_ts at 2026-07-06 00:00:00 UTC (10 seconds drift!)
    trade_payload = {
        "stream": "btcusdt@trade",
        "data": {
            "e": "trade",
            "E": 1783305600000,  # 2026-07-06 00:00:00 UTC
            "s": "BTCUSDT",
            "t": 123,
            "p": "50000.00",
            "q": "1.0",
            "T": 1783305600000,
        },
    }

    # Setup mock ws to receive the drift message
    mock_ws = AsyncMock()
    mock_ws.recv.side_effect = [
        json.dumps(trade_payload),
        asyncio.CancelledError(),  # Stop loop
    ]

    class MockConnect:
        async def __aenter__(self):
            return mock_ws

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

    with patch("websockets.connect", return_value=MockConnect()):
        await client.start()
        await asyncio.sleep(0.1)
        await client.stop()

    # System should have published a SystemStateEvent transitioning to HALTED mode
    sys_event = sys_queue.get_nowait()
    assert isinstance(sys_event, SystemStateEvent)
    assert sys_event.mode == SystemMode.HALTED
    assert "Clock drift" in sys_event.reason


@pytest.mark.asyncio
async def test_reconnect_limit_halt():
    settings = AppSettings()
    settings.exchange.symbols = ["BTC/USDT"]
    settings.risk.max_exchange_errors = 3
    event_bus = EventBus()
    clock = TestClock()

    client = BinanceMarketDataClient(settings, event_bus, clock)

    # Subscribe to SystemStateEvent
    sys_queue = event_bus.subscribe(SystemStateEvent)

    # websockets.connect raises exception every time
    mock_connect = MagicMock(side_effect=OSError("Network down"))

    # We mock asyncio.sleep to return immediately so the test runs quickly
    original_sleep = asyncio.sleep
    async def async_noop(*args, **kwargs):
        await original_sleep(0.001)

    with patch("websockets.connect", mock_connect), patch("asyncio.sleep", side_effect=async_noop):
        await client.start()
        # Allow loop to execute reconnect attempts using original sleep
        await original_sleep(0.1)
        await client.stop()

    # Reconnect count should have reached max_exchange_errors + 1
    # and system mode transitioned to HALTED
    assert client.reconnect_count > settings.risk.max_exchange_errors
    sys_event = sys_queue.get_nowait()
    assert isinstance(sys_event, SystemStateEvent)
    assert sys_event.mode == SystemMode.HALTED
    assert "Failed to reconnect" in sys_event.reason
