from datetime import date
from decimal import Decimal

from mini_claim.policy import Policy


def test_excluded_service_normalized():
    p = Policy("P1", "A", date(2026, 1, 1), date(2026, 12, 31), Decimal("10000000"), Decimal("0"),
               excluded_services=["XN01"])
    assert p.is_service_excluded("xn01 ") is True
    assert p.is_service_excluded(" XN 01") is True
    assert p.is_service_excluded("KB01") is False
