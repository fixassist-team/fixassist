from decimal import Decimal

from mini_claim.money import format_vnd


def test_format_groups_of_three():
    assert format_vnd(Decimal("123456")) == "123.456 đ"
    assert format_vnd(Decimal("500")) == "500 đ"
    assert format_vnd(Decimal("1234567")) == "1.234.567 đ"
