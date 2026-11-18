from datetime import date
from decimal import Decimal

from mini_claim.claims import Claim, LineItem
from mini_claim.eligibility import compute_payout
from mini_claim.policy import Policy


def test_copay_before_limit():
    p = Policy("P1", "A", date(2026, 1, 1), date(2026, 12, 31), Decimal("5000000"), Decimal("20"))
    c = Claim("C1", "P1", "BV-A01", [LineItem("PT01", "Phẫu thuật", Decimal("10000000"), date(2026, 5, 5))])
    assert compute_payout(c, p) == Decimal("5000000")
