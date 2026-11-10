from decimal import Decimal

from mini_claim.money import parse_amount


def test_decimal_comma():
    assert parse_amount("1.234.567,50") == Decimal("1234567.50")
    assert parse_amount("12,5") == Decimal("12.5")
    assert parse_amount("250.000,75 đ") == Decimal("250000.75")


def test_integer_amounts_still_work():
    assert parse_amount("1.234.567") == Decimal("1234567")
    assert parse_amount("500.000 đ") == Decimal("500000")
