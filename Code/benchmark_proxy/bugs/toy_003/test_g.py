from toy_claim.claims import dedupe_diagnoses

def test_order_kept():
    assert dedupe_diagnoses(['J01', 'A00', 'J01', 'B20']) == ['J01', 'A00', 'B20']
