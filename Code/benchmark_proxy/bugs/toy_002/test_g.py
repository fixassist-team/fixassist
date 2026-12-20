from toy_claim.claims import total_cost

def test_missing_amount():
    assert total_cost([{'amount': 5}, {}]) == 5
