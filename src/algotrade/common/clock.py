from abc import ABC, abstractmethod
from datetime import UTC, datetime


class Clock(ABC):
    """Abstract clock interface for getting the current system time."""

    @abstractmethod
    def utcnow(self) -> datetime:
        """Return the current time in UTC."""
        pass


class RealClock(Clock):
    """Clock implementation using real system time."""

    def utcnow(self) -> datetime:
        return datetime.now(UTC)


class TestClock(Clock):
    """Clock implementation for testing where time is manually controlled."""

    __test__ = False

    def __init__(self, initial_time: datetime | None = None):
        self._current_time = initial_time or datetime.now(UTC)

    def utcnow(self) -> datetime:
        return self._current_time

    def set_time(self, new_time: datetime) -> None:
        """Set the mock clock to a specific time."""
        if new_time.tzinfo is None:
            new_time = new_time.replace(tzinfo=UTC)
        self._current_time = new_time

    def advance_by(self, seconds: float) -> None:
        """Advance the mock clock by a number of seconds."""
        from datetime import timedelta

        self._current_time += timedelta(seconds=seconds)
