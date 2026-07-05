from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from algotrade.events.base import BaseEvent


class TradeEvent(BaseEvent):
    exchange: str
    symbol: str
    trade_id: str
    price: Decimal
    quantity: Decimal
    side: Literal["buy", "sell"]
    exchange_ts: datetime
    received_ts: datetime
    sequence: int | None = None


class OrderBookLevel(BaseModel):
    price: Decimal
    quantity: Decimal

    model_config = {"frozen": True}


class OrderBookSnapshot(BaseEvent):
    exchange: str
    symbol: str
    bids: list[OrderBookLevel]
    asks: list[OrderBookLevel]
    exchange_ts: datetime
    received_ts: datetime
    sequence: int
    last_update_id: int


class OrderBookDelta(BaseEvent):
    exchange: str
    symbol: str
    bids: list[OrderBookLevel]
    asks: list[OrderBookLevel]
    exchange_ts: datetime
    received_ts: datetime
    first_update_id: int
    last_update_id: int


class TickerEvent(BaseEvent):
    exchange: str
    symbol: str
    bid: Decimal
    ask: Decimal
    last: Decimal
    volume_24h: Decimal
    exchange_ts: datetime
    received_ts: datetime


class CandleEvent(BaseEvent):
    exchange: str
    symbol: str
    interval: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    open_ts: datetime
    close_ts: datetime
    is_closed: bool
