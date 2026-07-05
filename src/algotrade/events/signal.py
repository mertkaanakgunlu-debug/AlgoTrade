from decimal import Decimal
from typing import Any

from algotrade.common.types import OrderSide, OrderType, SignalType, TimeInForce
from algotrade.events.base import BaseEvent


class SignalEvent(BaseEvent):
    strategy_id: str
    symbol: str
    signal_type: SignalType
    strength: float
    reason: str
    metadata: dict[str, Any] | None = None


class OrderIntent(BaseEvent):
    strategy_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: Decimal
    limit_price: Decimal | None = None
    time_in_force: TimeInForce = TimeInForce.GTC
    reason: str
    confidence: float | None = None
    signal_event_id: str | None = None
