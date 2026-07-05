import asyncio
import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest

from algotrade.common.types import SystemMode
from algotrade.events.bus import EventBus
from algotrade.events.market import TradeEvent
from algotrade.events.system import SystemStateEvent
from algotrade.storage.writer import NDJSONEventWriter


@pytest.mark.asyncio
async def test_writer_manual_write_partitioning(tmp_path: Path):
    event_bus = EventBus()
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path), flush_interval=0.1)

    # 1. Test TradeEvent (market event -> exchange and symbol)
    now = datetime.now(UTC)
    trade_event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="trade-123",
        price=Decimal("65000.50"),
        quantity=Decimal("0.05"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    # 2. Test SystemStateEvent (global event -> no exchange/symbol)
    system_event = SystemStateEvent(
        mode=SystemMode.PAPER,
        reason="Test startup",
        triggered_by="UnitTest",
    )

    await writer.write(trade_event)
    await writer.write(system_event)

    # Verify events are in the buffer but not yet written to disk
    assert len(writer._buffer) == 2

    # Run flush
    await writer.flush()
    assert len(writer._buffer) == 0

    # Verify file paths and contents
    date_str = trade_event.created_ts.strftime("%Y-%m-%d")
    trade_path = tmp_path / "normalized" / "binance" / "BTC_USDT" / f"{date_str}.ndjson"
    system_path = tmp_path / "system" / f"{date_str}.ndjson"

    assert trade_path.exists()
    assert system_path.exists()

    # Read trade event line
    with open(trade_path, encoding="utf-8") as f:  # noqa: ASYNC230
        lines = f.readlines()
        assert len(lines) == 1
        data = json.loads(lines[0])
        assert data["exchange"] == "binance"
        assert data["symbol"] == "BTC/USDT"
        assert data["trade_id"] == "trade-123"

    # Read system event line
    with open(system_path, encoding="utf-8") as f:  # noqa: ASYNC230
        lines = f.readlines()
        assert len(lines) == 1
        data = json.loads(lines[0])
        assert data["mode"] == "paper"
        assert data["reason"] == "Test startup"


@pytest.mark.asyncio
async def test_writer_consume_and_periodic_flush(tmp_path: Path):
    event_bus = EventBus()
    # Use short flush interval
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path), flush_interval=0.05)

    await writer.start()
    try:
        now = datetime.now(UTC)
        trade_event = TradeEvent(
            exchange="binance",
            symbol="ETH/USDT",
            trade_id="trade-456",
            price=Decimal("3500.25"),
            quantity=Decimal("1.2"),
            side="sell",
            exchange_ts=now,
            received_ts=now,
        )

        await event_bus.publish(trade_event)

        # Wait for background tasks to consume and periodic flush to run
        await asyncio.sleep(0.15)

        date_str = trade_event.created_ts.strftime("%Y-%m-%d")
        trade_path = tmp_path / "normalized" / "binance" / "ETH_USDT" / f"{date_str}.ndjson"

        assert trade_path.exists()
        with open(trade_path, encoding="utf-8") as f:  # noqa: ASYNC230
            data = json.loads(f.read().strip())
            assert data["trade_id"] == "trade-456"
    finally:
        await writer.stop()


@pytest.mark.asyncio
async def test_writer_stop_drains_queue(tmp_path: Path):
    event_bus = EventBus()
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path), flush_interval=1.0)

    await writer.start()

    now = datetime.now(UTC)
    trade_event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="trade-drain",
        price=Decimal("65000.50"),
        quantity=Decimal("0.05"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    # Temporarily suspend consumption in writer by cancelling the consume task
    if writer._consume_task:
        writer._consume_task.cancel()
        try:
            await writer._consume_task
        except asyncio.CancelledError:
            pass
        writer._consume_task = None

    # Now publish to the bus. Since the queue exists and is subscribed,
    # the event will be put in writer._queue, but not consumed because _consume_task is None.
    await event_bus.publish(trade_event)

    # Check that event is indeed in the queue but not yet in the writer's buffer or disk
    assert writer._queue is not None
    assert writer._queue.qsize() == 1
    assert len(writer._buffer) == 0

    # Call stop(). It should drain the queue, serialize the event, and flush it.
    await writer.stop()

    # Verify it got written
    date_str = trade_event.created_ts.strftime("%Y-%m-%d")
    trade_path = tmp_path / "normalized" / "binance" / "BTC_USDT" / f"{date_str}.ndjson"
    assert trade_path.exists()


@pytest.mark.asyncio
async def test_writer_resilience_to_write_failure(tmp_path: Path):
    event_bus = EventBus()
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path), flush_interval=0.1)

    now = datetime.now(UTC)
    trade_event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="trade-fail",
        price=Decimal("65000.50"),
        quantity=Decimal("0.05"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    await writer.write(trade_event)

    # Mock _write_lines_to_file to raise an exception
    with patch.object(writer, "_write_lines_to_file", side_effect=OSError("Disk full/permission error")):
        # Flush should catch the error and log it, but NOT raise an exception
        # that would crash the calling process/loop.
        await writer.flush()

    # Verify buffer is cleared (since we tried to flush it and cleared it)
    assert len(writer._buffer) == 0
