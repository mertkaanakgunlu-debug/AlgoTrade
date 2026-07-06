import asyncio
import json
from collections.abc import Generator
from pathlib import Path

import structlog

from algotrade.events.base import BaseEvent
from algotrade.events.bus import EventBus

# Explicitly import all event classes so they are registered as subclasses of BaseEvent
from algotrade.events.market import (  # noqa: F401
    CandleEvent,
    OrderBookDelta,
    OrderBookSnapshot,
    TickerEvent,
    TradeEvent,
)
from algotrade.events.order import ExecutionReport, FillEvent  # noqa: F401
from algotrade.events.risk import RiskDecision  # noqa: F401
from algotrade.events.signal import OrderIntent, SignalEvent  # noqa: F401
from algotrade.events.system import ConnectionStatusEvent, SystemStateEvent  # noqa: F401

logger = structlog.get_logger()


def get_event_class_map() -> dict[str, type[BaseEvent]]:
    """Helper to recursively map all loaded BaseEvent subclasses by name."""
    classes = {}
    def _collect(cls: type[BaseEvent]):
        for sub in cls.__subclasses__():
            classes[sub.__name__] = sub
            _collect(sub)
    _collect(BaseEvent)
    return classes


class NDJSONEventReader:
    """Reads and deserializes events from date-partitioned NDJSON files."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)
        self._class_map = get_event_class_map()

    def read_events(self) -> Generator[BaseEvent, None, None]:
        """Synchronously read and deserialize events from the partition file."""
        if not self.file_path.exists():
            logger.warning("storage_reader_file_not_found", file=str(self.file_path))
            return

        with self.file_path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    event_type_name = data.get("_event_type")
                    if not event_type_name:
                        logger.warning("storage_reader_missing_event_type", file=str(self.file_path), data=data)
                        continue

                    event_cls = self._class_map.get(event_type_name)
                    if not event_cls:
                        logger.warning(
                            "storage_reader_unknown_event_type",
                            file=str(self.file_path),
                            event_type=event_type_name,
                        )
                        continue

                    # Validate and yield the instance
                    yield event_cls.model_validate(data)
                except Exception as e:
                    logger.error(
                        "storage_reader_deserialization_failed",
                        file=str(self.file_path),
                        error=str(e),
                    )


class NDJSONEventReplayer:
    """Replays historical events back to the EventBus with speed and ordering control."""

    def __init__(
        self,
        event_bus: EventBus,
        speed_multiplier: float | None = 1.0,
    ) -> None:
        self.event_bus = event_bus
        self.speed_multiplier = speed_multiplier

    async def replay_files(self, file_paths: list[Path | str]) -> int:
        """
        Replay events from the given list of files in chronological order (sorted by created_ts).
        If speed_multiplier is None or <= 0, replays as fast as possible.
        """
        all_events: list[BaseEvent] = []

        # Read all events from files
        for path_str in file_paths:
            reader = NDJSONEventReader(path_str)
            all_events.extend(reader.read_events())

        if not all_events:
            return 0

        # Sort all events chronologically
        all_events.sort(key=lambda e: e.created_ts)

        last_event_ts = None
        events_replayed = 0

        for event in all_events:
            if self.speed_multiplier is not None and self.speed_multiplier > 0:
                if last_event_ts is not None:
                    # Calculate time delta in seconds
                    delta = (event.created_ts - last_event_ts).total_seconds()
                    if delta > 0:
                        sleep_time = delta / self.speed_multiplier
                        await asyncio.sleep(sleep_time)

            await self.event_bus.publish(event)
            last_event_ts = event.created_ts
            events_replayed += 1

        return events_replayed
