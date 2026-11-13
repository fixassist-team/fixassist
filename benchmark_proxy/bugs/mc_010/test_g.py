from datetime import date
from decimal import Decimal

from mini_claim.claims import Claim, LineItem
from mini_claim.eligibility import compute_payout
from mini_claim.policy import Policy


def policy(limit="10000000", copay="0"):
    return Policy("P1", "Nguyễn Văn A", date(2026, 1, 1), date(2026, 12, 31), Decimal(limit), Decimal(copay))


def claim(amount):
    return Claim("C1", "P1", "BV-A01", [LineItem("KB01", "Khám bệnh", Decimal(amount), date(2026, 6, 15))], [])


def test_used_limit_is_deducted():
    assert compute_payout(claim("5000000"), policy(), used=Decimal("8000000")) == Decimal("2000000")


def test_limit_exhausted():
    assert compute_payout(claim("5000000"), policy(), used=Decimal("12000000")) == Decimal("0")


def test_unused_limit():
    assert compute_payout(claim("5000000"), policy()) == Decimal("5000000")
