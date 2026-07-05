from decimal import Decimal

from pydantic import Field

from algotrade.common.types import RiskAction
from algotrade.events.base import BaseEvent


class RiskDecision(BaseEvent):
    order_intent_id: str
    action: RiskAction
    reason: str
    violations: list[str] = Field(default_factory=list)
    modified_quantity: Decimal | None = None
    risk_check_duration_us: int
