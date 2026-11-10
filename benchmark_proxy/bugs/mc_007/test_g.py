from datetime import date
from decimal import Decimal

from mini_claim.claims import LineItem, line_total, total_cost


def test_quantity_counted():
    thuoc = LineItem("TH01", "Thuốc kháng sinh", Decimal("150000"), date(2026, 3, 3), quantity=2)
    kham = LineItem("KB01", "Khám bệnh", Decimal("300000"), date(2026, 3, 3))
    assert line_total(thuoc) == Decimal("300000")
    assert total_cost([thuoc, kham]) == Decimal("600000")
