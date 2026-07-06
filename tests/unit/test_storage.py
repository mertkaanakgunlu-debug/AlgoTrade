import asyncio
import json
import sqlite3
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest

from algotrade.common.types import SystemMode
from algotrade.events.bus import EventBus
from algotrade.events.market import TradeEvent
from algotrade.events.system import SystemStateEvent
from algotrade.storage.metadata import MetadataDB
from algotrade.storage.reader import NDJSONEventReader, NDJSONEventReplayer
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
        assert data["_event_type"] == "TradeEvent"

    # Read system event line
    with open(system_path, encoding="utf-8") as f:  # noqa: ASYNC230
        lines = f.readlines()
        assert len(lines) == 1
        data = json.loads(lines[0])
        assert data["mode"] == "paper"
        assert data["reason"] == "Test startup"
        assert data["_event_type"] == "SystemStateEvent"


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
            assert data["_event_type"] == "TradeEvent"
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


def test_metadata_db_basic(tmp_path: Path):
    db_file = tmp_path / "metadata.db"
    db = MetadataDB(db_path=str(db_file), schema_version=1)

    # Initialize tables
    db.initialize()
    assert db_file.exists()

    # Verify schema version table
    with sqlite3.connect(str(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT version FROM schema_info")
        assert cursor.fetchone()[0] == 1

    # Assert initialization works with same version
    db.initialize()

    # Assert initialization fails with version mismatch
    db_mismatch = MetadataDB(db_path=str(db_file), schema_version=2)
    with pytest.raises(ValueError, match="Database schema version mismatch"):
        db_mismatch.initialize()

    # Upsert new partition
    now = datetime.now(UTC)
    db.upsert_partition(
        file_path="data/normalized/binance/BTC_USDT/2026-07-06.ndjson",
        exchange="binance",
        symbol="BTC_USDT",
        date_str="2026-07-06",
        add_event_count=10,
        batch_min_ts=now - timedelta(minutes=5),
        batch_max_ts=now,
    )

    # Query partition
    partitions = db.get_partitions(exchange="binance", symbol="BTC_USDT")
    assert len(partitions) == 1
    assert partitions[0]["event_count"] == 10
    assert partitions[0]["file_path"] == "data/normalized/binance/BTC_USDT/2026-07-06.ndjson"

    # Upsert to update/append counts
    db.upsert_partition(
        file_path="data/normalized/binance/BTC_USDT/2026-07-06.ndjson",
        exchange="binance",
        symbol="BTC_USDT",
        date_str="2026-07-06",
        add_event_count=5,
        batch_min_ts=now - timedelta(minutes=10),
        batch_max_ts=now + timedelta(minutes=1),
    )

    # Assert updated metrics
    partitions = db.get_partitions()
    assert len(partitions) == 1
    assert partitions[0]["event_count"] == 15


@pytest.mark.asyncio
async def test_writer_with_metadata_db(tmp_path: Path):
    db_file = tmp_path / "metadata.db"
    db = MetadataDB(db_path=str(db_file), schema_version=1)
    db.initialize()

    event_bus = EventBus()
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path), metadata_db=db)

    now = datetime.now(UTC)
    trade_event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="trade-m",
        price=Decimal("65000.50"),
        quantity=Decimal("0.05"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
    )

    await writer.write(trade_event)
    await writer.flush()

    partitions = db.get_partitions(exchange="binance")
    assert len(partitions) == 1
    assert partitions[0]["event_count"] == 1


def test_reader_serialization_roundtrip(tmp_path: Path):
    event_bus = EventBus()
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path))

    now = datetime(2026, 7, 6, 2, 0, 0, tzinfo=UTC)
    trade_event = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="roundtrip-1",
        price=Decimal("65000.00"),
        quantity=Decimal("0.1"),
        side="buy",
        exchange_ts=now,
        received_ts=now,
        created_ts=now,
    )

    # Write event
    writer._write_to_buffer(trade_event)
    target_path = writer._get_target_path(trade_event)
    asyncio.run(writer.flush())

    # Read event using NDJSONEventReader
    reader = NDJSONEventReader(target_path)
    events = list(reader.read_events())

    assert len(events) == 1
    read_event = events[0]
    assert isinstance(read_event, TradeEvent)
    assert read_event.trade_id == "roundtrip-1"
    assert read_event.price == Decimal("65000.00")
    assert isinstance(read_event.price, Decimal)
    assert read_event.quantity == Decimal("0.1")
    assert read_event.exchange == "binance"
    assert read_event.symbol == "BTC/USDT"


@pytest.mark.asyncio
async def test_replayer_chronological_and_fast(tmp_path: Path):
    event_bus = EventBus()
    writer = NDJSONEventWriter(event_bus=event_bus, data_dir=str(tmp_path))

    base_time = datetime(2026, 7, 6, 12, 0, 0, tzinfo=UTC)

    e1 = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="t1",
        price=Decimal("100"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=base_time,
        received_ts=base_time,
        created_ts=base_time,
    )

    e2 = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="t2",
        price=Decimal("101"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=base_time + timedelta(seconds=1),
        received_ts=base_time + timedelta(seconds=1),
        created_ts=base_time + timedelta(seconds=1),
    )

    e3 = TradeEvent(
        exchange="binance",
        symbol="BTC/USDT",
        trade_id="t3",
        price=Decimal("102"),
        quantity=Decimal("1"),
        side="buy",
        exchange_ts=base_time + timedelta(seconds=2),
        received_ts=base_time + timedelta(seconds=2),
        created_ts=base_time + timedelta(seconds=2),
    )

    # Write them in reverse/unsorted order to test replayer sorting
    await writer.write(e3)
    await writer.write(e1)
    await writer.write(e2)
    await writer.flush()

    date_str = base_time.strftime("%Y-%m-%d")
    partition_file = tmp_path / "normalized" / "binance" / "BTC_USDT" / f"{date_str}.ndjson"

    # Set up replayer in fast-forward mode (speed_multiplier=None)
    replayer = NDJSONEventReplayer(event_bus=event_bus, speed_multiplier=None)

    # Subscribe to the event bus
    queue = event_bus.subscribe(TradeEvent)

    # Replay
    events_replayed = await replayer.replay_files([partition_file])
    assert events_replayed == 3

    # Draining subscription queue and verify order
    r1 = queue.get_nowait()
    r2 = queue.get_nowait()
    r3 = queue.get_nowait()

    assert isinstance(r1, TradeEvent)
    assert isinstance(r2, TradeEvent)
    assert isinstance(r3, TradeEvent)

    assert r1.trade_id == "t1"
    assert r2.trade_id == "t2"
    assert r3.trade_id == "t3"

    # Test chronological spacing with multiplier
    replayer_paced = NDJSONEventReplayer(event_bus=event_bus, speed_multiplier=100.0) # 100x speed
    start_time = datetime.now(UTC)
    await replayer_paced.replay_files([partition_file])
    duration = (datetime.now(UTC) - start_time).total_seconds()
    # 2 seconds delta / 100 = 0.02 seconds expected duration
    assert duration >= 0.01
