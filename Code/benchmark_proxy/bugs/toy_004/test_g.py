from toy_claim.policy import copay

def test_new_copay_rate():
    assert copay(1000) == 300
