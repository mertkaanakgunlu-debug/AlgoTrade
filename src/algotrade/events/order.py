from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from algotrade.common.types import OrderSide, OrderStatus, OrderType, TimeInForce
from algotrade.events.base import BaseEvent


class Order(BaseModel):
    client_order_id: str
    exchange_order_id: str | None = None
    strategy_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: Decimal
    filled_quantity: Decimal = Decimal("0")
    limit_price: Decimal | None = None
    average_fill_price: Decimal | None = None
    status: OrderStatus = OrderStatus.CREATED
    time_in_force: TimeInForce = TimeInForce.GTC
    order_intent_id: str
    risk_decision_id: str
    created_ts: datetime
    submitted_ts: datetime | None = None
    acknowledged_ts: datetime | None = None
    last_fill_ts: datetime | None = None
    status_updated_ts: datetime | None = None
    total_fees: Decimal = Decimal("0")
    fee_currency: str = "USDT"

    @property
    def remaining_quantity(self) -> Decimal:
        return self.quantity - self.filled_quantity


class FillEvent(BaseEvent):
    client_order_id: str
    exchange_order_id: str | None = None
    fill_price: Decimal
    fill_quantity: Decimal
    fee: Decimal
    fee_currency: str
    is_maker: bool
    exchange_ts: datetime
    received_ts: datetime


class ExecutionReport(BaseEvent):
    client_order_id: str
    exchange_order_id: str | None = None
    status: OrderStatus
    filled_quantity: Decimal
    average_price: Decimal | None = None
    fee: Decimal = Decimal("0")
    fee_currency: str = "USDT"
    is_maker: bool | None = None
    reject_reason: str | None = None
    exchange_ts: datetime | None = None
    received_ts: datetime
