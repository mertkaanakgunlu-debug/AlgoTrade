from algotrade.common.types import ConnectionState, SystemMode
from algotrade.events.base import BaseEvent


class ConnectionStatusEvent(BaseEvent):
    exchange: str
    stream: str
    state: ConnectionState
    error_message: str | None = None
    reconnect_count: int = 0
    clock_drift_ms: float | None = None


class SystemStateEvent(BaseEvent):
    mode: SystemMode
    reason: str
    triggered_by: str
