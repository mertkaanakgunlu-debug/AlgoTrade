from datetime import UTC, datetime

from algotrade.common.clock import RealClock, TestClock


def test_real_clock():
    clock = RealClock()
    t1 = clock.utcnow()
    t2 = clock.utcnow()
    assert t1.tzinfo == UTC
    assert t2 >= t1


def test_test_clock():
    initial = datetime(2026, 7, 6, 2, 0, 0, tzinfo=UTC)
    clock = TestClock(initial)
    assert clock.utcnow() == initial

    # Test setting time
    new_time = datetime(2026, 7, 6, 3, 0, 0, tzinfo=UTC)
    clock.set_time(new_time)
    assert clock.utcnow() == new_time

    # Test advancing time
    clock.advance_by(60.0)
    assert clock.utcnow() == datetime(2026, 7, 6, 3, 1, 0, tzinfo=UTC)
