from datetime import datetime, timedelta, timezone
from decimal import Decimal
from permits.services import fee_for, zone_allowed, active_duration_days


def test_fee_enforces_minimum():
    assert fee_for(Decimal("80")) == Decimal("50.00")
    assert fee_for(Decimal("200")) == Decimal("100.00")


def test_zone_limits_are_enforced():
    assert zone_allowed("B", 3)
    assert not zone_allowed("B", 4)
    assert not zone_allowed("C", 3)
    assert not zone_allowed("A", 0)


def test_review_clock_excludes_paused_intervals():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    intervals = [(t, t + timedelta(days=12)),
                 (t + timedelta(days=17), t + timedelta(days=30))]
    assert active_duration_days(intervals, t + timedelta(days=30)) == 25
