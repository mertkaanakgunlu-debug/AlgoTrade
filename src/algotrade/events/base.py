from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class BaseEvent(BaseModel):
    """Base class for all immutable events in the system."""

    event_id: str = Field(default_factory=lambda: str(uuid4()))
    correlation_id: str | None = None
    created_ts: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = {"frozen": True}
