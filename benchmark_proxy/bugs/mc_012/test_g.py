from datetime import date
from decimal import Decimal

from mini_claim.claims import Claim, LineItem
from mini_claim.eligibility import compute_payout
from mini_claim.policy import Policy


def policy(limit="10000000", copay="0"):
    return Policy("P1", "Nguyễn Văn A", date(2026, 1, 1), date(2026, 12, 31), Decimal(limit), Decimal(copay))


def claim(amount):
    return Claim("C1", "P1", "BV-A01", [LineItem("KB01", "Khám bệnh", Decimal(amount), date(2026, 6, 15))], [])


def test_valid_claim_is_paid():
    assert compute_payout(claim("1000000"), policy()) == Decimal("1000000")


def test_copay_applied():
    assert compute_payout(claim("1000000"), policy(copay="20")) == Decimal("800000")
