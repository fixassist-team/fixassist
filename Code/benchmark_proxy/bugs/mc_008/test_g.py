from datetime import date
from decimal import Decimal

from mini_claim.claims import LineItem, dedupe_items


def test_revisit_same_code_different_day():
    a = LineItem("KB01", "Tái khám", Decimal("300000"), date(2026, 3, 3))
    b = LineItem("KB01", "Tái khám", Decimal("300000"), date(2026, 3, 10))
    assert dedupe_items([a, b]) == [a, b]
    assert dedupe_items([a, LineItem("KB01", "Tái khám", Decimal("300000"), date(2026, 3, 3)), b]) == [a, b]
