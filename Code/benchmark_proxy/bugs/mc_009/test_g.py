from mini_claim.claims import add_diagnosis, load_claim


def raw(cid):
    return {"claim_id": cid, "policy_id": "P1", "facility_id": "BV-A01",
            "items": [{"code": "KB01", "amount": "300.000", "service_date": "2026-03-03"}]}


def test_diagnoses_not_shared():
    c1, c2 = load_claim(raw("C1")), load_claim(raw("C2"))
    add_diagnosis(c1, "J01")
    assert c1.diagnoses == ["J01"]
    assert c2.diagnoses == []
    assert load_claim(raw("C3")).diagnoses == []
