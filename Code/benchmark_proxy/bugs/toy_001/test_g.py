from toy_claim.money import parse_money

def test_thousands():
    assert parse_money('1.234.567') == 1234567
