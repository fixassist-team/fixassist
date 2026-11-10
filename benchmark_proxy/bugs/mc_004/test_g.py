from datetime import date
from decimal import Decimal

from mini_claim.policy import Policy, is_within_coverage

START, END = date(2026, 1, 1), date(2026, 12, 31)


def test_last_day_is_covered():
    assert is_within_coverage(START, END, END) is True
    p = Policy("P1", "A", START, END, Decimal("10000000"), Decimal("0"))
    assert p.covers(date(2026, 12, 31)) is True


def test_bounds_unchanged():
    assert is_within_coverage(START, END, START) is True
    assert is_within_coverage(START, END, date(2027, 1, 1)) is False
