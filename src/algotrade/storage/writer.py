import asyncio
from pathlib import Path

import structlog

from algotrade.events.base import BaseEvent
from algotrade.events.bus import EventBus

logger = structlog.get_logger()


class NDJSONEventWriter:
    """
    Saves events published to the event bus to date-partitioned NDJSON files.

    Path partitioning:
    - If event has 'exchange' and 'symbol' attributes:
      {data_dir}/normalized/{exchange}/{symbol_normalized}/{yyyy-mm-dd}.ndjson
    - Otherwise (global/system events):
      {data_dir}/system/{yyyy-mm-dd}.ndjson
    """

    def __init__(
        self,
        event_bus: EventBus,
        data_dir: str = "data",
        flush_interval: float = 1.0,
        queue_max_size: int = 10000,
    ) -> None:
        self.event_bus = event_bus
        self.data_dir = data_dir
        self.flush_interval = flush_interval
        self.queue_max_size = queue_max_size

        self._buffer: dict[str, list[str]] = {}
        self._queue: asyncio.Queue[BaseEvent] | None = None
        self._consume_task: asyncio.Task[None] | None = None
        self._flush_task: asyncio.Task[None] | None = None
        self._running = False
        self._lock = asyncio.Lock()
        self._flush_lock = asyncio.Lock()

    async def start(self) -> None:
        """Start background consumer and flush tasks."""
        async with self._lock:
            if self._running:
                return
            self._running = True

            # Subscribe to the event bus
            self._queue = self.event_bus.subscribe(
                "*",
                max_size=self.queue_max_size,
                block_on_full=False,
            )

            self._consume_task = asyncio.create_task(self._consume_loop())
            self._flush_task = asyncio.create_task(self._flush_loop())

            logger.info("storage_writer_started", data_dir=self.data_dir, flush_interval=self.flush_interval)

    async def stop(self) -> None:
        """Stop background tasks and flush remaining buffer contents."""
        async with self._lock:
            if not self._running:
                return
            self._running = False

            # Drain queue to catch all pending events
            if self._queue:
                while not self._queue.empty():
                    try:
                        event = self._queue.get_nowait()
                        self._write_to_buffer(event)
                        self._queue.task_done()
                    except asyncio.QueueEmpty:
                        break
                    except Exception as e:
                        logger.error("storage_writer_drain_error", error=str(e))

            # Unsubscribe from EventBus
            if self._queue:
                self.event_bus.unsubscribe("*", self._queue)
                self._queue = None

            if self._consume_task:
                self._consume_task.cancel()
                try:
                    await self._consume_task
                except asyncio.CancelledError:
                    pass
                self._consume_task = None

            if self._flush_task:
                self._flush_task.cancel()
                try:
                    await self._flush_task
                except asyncio.CancelledError:
                    pass
                self._flush_task = None

        # Final flush to ensure no data is lost
        await self.flush()
        logger.info("storage_writer_stopped")

    async def write(self, event: BaseEvent) -> None:
        """Manually append an event to the write buffer."""
        self._write_to_buffer(event)

    def _write_to_buffer(self, event: BaseEvent) -> None:
        """Serialize event and append to internal path-based buffer."""
        try:
            event_json = event.model_dump_json()
        except Exception as e:
            logger.error(
                "storage_writer_serialization_failed",
                event_id=event.event_id,
                error=str(e),
            )
            return

        target_path = self._get_target_path(event)
        path_str = str(target_path)

        if path_str not in self._buffer:
            self._buffer[path_str] = []
        self._buffer[path_str].append(event_json + "\n")

    def _get_target_path(self, event: BaseEvent) -> Path:
        """Compute the partitioning path for an event."""
        date_str = event.created_ts.strftime("%Y-%m-%d")

        if hasattr(event, "exchange") and hasattr(event, "symbol"):
            exchange = str(getattr(event, "exchange"))  # noqa: B009
            symbol = str(getattr(event, "symbol"))  # noqa: B009
            symbol_dir = symbol.replace("/", "_")
            return Path(self.data_dir) / "normalized" / exchange / symbol_dir / f"{date_str}.ndjson"

        return Path(self.data_dir) / "system" / f"{date_str}.ndjson"

    async def flush(self) -> None:
        """Flush all buffered events to their respective files."""
        async with self._flush_lock:
            if not self._buffer:
                return

            # Copy buffer and clear it
            buffer_copy = self._buffer
            self._buffer = {}

            for path_str, lines in buffer_copy.items():
                try:
                    path = Path(path_str)
                    await asyncio.to_thread(self._write_lines_to_file, path, lines)
                except Exception as e:
                    logger.error(
                        "storage_writer_flush_failed",
                        path=path_str,
                        error=str(e),
                    )

    def _write_lines_to_file(self, path: Path, lines: list[str]) -> None:
        """Synchronous file writing helper to run in asyncio.to_thread."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.writelines(lines)

    async def _consume_loop(self) -> None:
        """Loop reading from event bus subscription queue."""
        queue = self._queue
        if queue is None:
            return
        while self._running:
            try:
                event = await queue.get()
                self._write_to_buffer(event)
                queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("storage_writer_consume_error", error=str(e))

    async def _flush_loop(self) -> None:
        """Periodic flush loop."""
        while self._running:
            try:
                await asyncio.sleep(self.flush_interval)
                await self.flush()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("storage_writer_flush_loop_error", error=str(e))
