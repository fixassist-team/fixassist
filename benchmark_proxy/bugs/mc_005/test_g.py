from datetime import date
from decimal import Decimal

from mini_claim.policy import load_policy


def test_missing_excluded_services():
    p = load_policy({"policy_id": "P2", "holder": "B", "start": "2026-01-01", "end": "2026-12-31",
                     "annual_limit": "5.000.000", "copay_percent": "10"})
    assert p.excluded_services == []
    assert p.annual_limit == Decimal("5000000")
