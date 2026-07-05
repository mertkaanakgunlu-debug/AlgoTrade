import asyncio
from typing import Any

import structlog

from algotrade.events.base import BaseEvent

logger = structlog.get_logger()


class QueueFullError(Exception):
    """Raised when an event queue is full and cannot accept new events."""

    pass


class EventBus:
    """
    asyncio.Queue-based event bus supporting typed channels, publish/subscribe,
    and backpressure/drop policies.
    """

    def __init__(self, default_max_size: int = 1000):
        self.default_max_size = default_max_size
        # Map event types to sets of queues
        self._subscribers: dict[
            type[BaseEvent] | str,
            set[asyncio.Queue[BaseEvent]],
        ] = {}
        # Track max sizes for each queue
        self._queue_configs: dict[asyncio.Queue[BaseEvent], dict[str, Any]] = {}

    def subscribe(
        self,
        event_type: type[BaseEvent] | str,
        max_size: int | None = None,
        block_on_full: bool = True,
    ) -> asyncio.Queue[BaseEvent]:
        """
        Subscribe to a specific event type or wildcard '*'.
        Returns an asyncio.Queue from which the subscriber reads events.
        """
        size = max_size if max_size is not None else self.default_max_size
        queue: asyncio.Queue[BaseEvent] = asyncio.Queue(maxsize=size)

        if event_type not in self._subscribers:
            self._subscribers[event_type] = set()

        self._subscribers[event_type].add(queue)
        self._queue_configs[queue] = {
            "block_on_full": block_on_full,
            "event_type": event_type,
        }
        return queue

    def unsubscribe(
        self,
        event_type: type[BaseEvent] | str,
        queue: asyncio.Queue[BaseEvent],
    ) -> None:
        """Unsubscribe a queue from an event type."""
        if event_type in self._subscribers:
            self._subscribers[event_type].discard(queue)
            if not self._subscribers[event_type]:
                del self._subscribers[event_type]
        if queue in self._queue_configs:
            del self._queue_configs[queue]

    async def publish(self, event: BaseEvent) -> None:
        """
        Publish an event to all subscribed queues.
        Handles backpressure based on queue configuration (block or raise/drop).
        """
        queues_to_notify: set[asyncio.Queue[BaseEvent]] = set()

        # 1. Gather exact match subscribers
        event_type = type(event)
        if event_type in self._subscribers:
            queues_to_notify.update(self._subscribers[event_type])

        # 2. Gather wildcard subscribers
        if "*" in self._subscribers:
            queues_to_notify.update(self._subscribers["*"])

        if not queues_to_notify:
            return

        # 3. Publish to each queue
        for queue in queues_to_notify:
            config = self._queue_configs.get(queue, {"block_on_full": True})
            block = config["block_on_full"]

            if block:
                try:
                    await queue.put(event)
                except Exception as e:
                    logger.error(
                        "event_bus_publish_block_failed",
                        error=str(e),
                        event_id=event.event_id,
                    )
            else:
                try:
                    queue.put_nowait(event)
                except asyncio.QueueFull:
                    logger.warn(
                        "event_bus_queue_full_dropping",
                        event_id=event.event_id,
                        event_type=type(event).__name__,
                        max_size=queue.maxsize,
                    )
                    # If not blocking, we drop the oldest event to make room for the new one (drop-oldest policy)
                    try:
                        queue.get_nowait()
                        queue.put_nowait(event)
                    except Exception as e:
                        logger.error("event_bus_drop_oldest_failed", error=str(e))
