from decimal import Decimal

from mini_claim.money import format_vnd, round_vnd


def test_round_half_up():
    assert round_vnd(Decimal("12344.5")) == Decimal("12345")
    assert round_vnd(Decimal("2.5")) == Decimal("3")
    assert format_vnd(Decimal("1000.5")) == "1.001 đ"
